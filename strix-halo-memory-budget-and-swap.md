---
type: Concept
title: Memory Budget and Swap on a 128 GB Strix Halo
description: Where the RAM goes when a large model is loaded, why RAM-backed swap (zram) defeats memory reclaim on this machine, and the procedures that keep the host responsive.
tags: [memory, swap, zram, btrfs, strix-halo, linux]
generated: { by: dsh/qwen3.8-flash-next, at: 2026-12-09T02:20:00Z }
created: 2026-12-08
---

# Memory Budget and Swap

On this machine the failure mode that costs the most time is not a crash. It is the **livelock**: the GPU has pinned so much of RAM that the kernel spends all its CPU trying to reclaim memory and makes no progress, the desktop becomes unresponsive, and there is no OOM-kill message in the log because the OOM killer never ran. Understanding the budget prevents it.

## Where the memory goes

A large model loaded onto the iGPU lives in GTT pages — system RAM registered for GPU use (`hipHostRegister` on the ROCm path). Three properties matter:

1. GTT pages **are** RAM. A 95 GiB GPU allocation consumes 95 GiB of the 125 GiB you can see in `free`.
2. GTT pages are **not swappable**. They stay pinned no matter what the kernel wants.
3. GTT pages are **invisible to per-process RSS**. `top` shows no single large process; `free` shows a nearly full machine. Trust `MemAvailable`, not process tables.

The reference configuration — one flagship model with two 262k sessions — pins roughly 95 GiB, which leaves **about 30 GiB** for the operating system, the desktop, containers, other model services, and KV cache growth. That is the whole budget.

## The zram trap

Fedora's default compressed swap, zram, lives **in RAM**. Measured on the reference machine: 8.20 GiB of swapped pages occupied 4.19 GiB of real RAM — a 1.96:1 ratio. Evicting a page to zram therefore reclaimed only about half its size, so during memory pressure the kernel was fighting itself. That is a large part of why the [2026-09-25 freeze](strix-halo-gufo-engine.md) accumulated 15 GiB of "swapped" state without freeing the host.

A **disk swapfile reclaims 100% per page**. Since 2026-09-26 the reference machine runs a 32 GiB swapfile as its only swap device, with cold services parked on disk and `MemAvailable` holding ~16 GiB with the flagship model resident.

### Creating the swapfile on btrfs (Fedora default filesystem)

Fedora formats with btrfs and compression on. btrfs refuses swapfiles that are copy-on-write, and the `chattr +C` flag must be set **before any bytes are written** — `fallocate` first, `chattr` second, leaves the existing extents COW and `swapon` fails with "swapfile must not be copy-on-write".

```bash
sudo touch /swapfile
sudo chattr +C /swapfile        # empty file, so the flag covers everything
sudo chmod 600 /swapfile
sudo fallocate -l 32G /swapfile
sudo lsattr /swapfile           # expect a C in the flags column
sudo mkswap /swapfile
sudo swapon /swapfile
```

Add to fstab with a high priority: `/swapfile none swap sw,pri=200 0 0`. On ext4, skip the `chattr` step.

> [!WARNING]
> With a single swap device, never run `swapoff` while it holds pages. `swapoff` must move every page somewhere, and with no second device the only destination is RAM. On the reference machine `swapoff /swapfile && swapon -a` once pulled 14.5 GiB back into a machine that already had 2.9 GiB free; on a machine with a model resident it can simply fail with "insufficient memory to stop swapping".

## Forcing reclaim: memory.reclaim, not swappiness

Raising `vm.swappiness` does **not** push idle services out; the kernel only reclaims when it is already under pressure. The reference machine raised swappiness from 10 to 150 and moved 0.5 GiB over several minutes. (Also note: Fedora's `tuned` accelerator-performance profile re-applies its own `vm.swappiness=10`, so a `/etc/sysctl.d` override can be silently clobbered.)

The cgroup v2 interface does initiate eviction, needs no privileges, and works:

```bash
CG=/sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service
echo 8G > "$CG/memory.reclaim"
```

`MemAvailable` rises almost exactly in step. The reference machine automates this as a timer that runs every 2 minutes when `MemAvailable` drops below 8 GiB, which parks idle services (image generation, speech recognition, the model manager itself — 1–6 GiB each) on the swapfile. Their pages fault back in when used, costing one slow first request.

> [!NOTE]
> Swap contents do not survive a reboot. Run the reclaim pass once after boot, or the cold services come back resident and the headroom collapses again when the big model loads.

## Budget rules learned from incidents

- **Load is the pressure event.** Pinning ~91 GiB pushes roughly 9 GiB of cold anonymous memory out even when the configuration is otherwise stable. Check `MemAvailable` at load time, not just at rest.
- **Bench numbers do not transfer to production hosts.** The same engine configuration measured 3.9–4.5 GiB available at load on a clean bench host and 913 MiB on the working desktop. Measure on your real host.
- **Do not load two 90 GB-class models at once.** Two copies of the flagship model loaded concurrently OOM-killed the reference host (2026-09-07). Use the swap-style model manager pattern: one heavyweight model resident, others swapped on demand.
- **Watch `MemAvailable` floors, not averages.** Recorded floors during large-model use: ~9.4 GiB during steady 55k–70k benchmarks; ~5 GiB at a 42k prompt on a lighter config; ~1.7 GiB under two concurrent uncached 30k prefills; 913 MiB during the freeze. A floor under ~2 GiB predicts trouble.

## Related

- [Strix Halo Hardware and Unified Memory](strix-halo-hardware-and-unified-memory.md) — why GTT pages are RAM
- [Gufo Inference Engine](strix-halo-gufo-engine.md) — the sessions × context memory product
- [The Reference Inference Stack](strix-halo-inference-stack.md) — one-heavyweight-model scheduling
