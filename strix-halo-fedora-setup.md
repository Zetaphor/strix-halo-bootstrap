---
type: Runbook
title: Fedora Setup for Strix Halo Inference
description: Fedora Linux configuration needed before inference works well on a Ryzen AI MAX+ 395 — GPU clock pinning, IOMMU, kernel module checks, and the ROCm toolbox layer.
tags: [fedora, linux, strix-halo, setup, rocm, vulkan]
generated: { by: dsh/qwen3.8-flash-next, at: 2026-12-09T03:20:00Z }
created: 2026-12-08
---

# Fedora Setup for Strix Halo Inference

Fedora works out of the box for basic inference on the Ryzen AI MAX+ 395, but three settings decide most of your real-world speed. Do them before you download any model. Each item below gives the symptom first, then the fix.

## 1. Force the GPU to its high clock (critical)

**Symptom:** Token generation and prompt processing feel half as fast as published numbers, even with a small model. `pp_dpm_sclk` shows the GPU parked at 602 MHz.

**Cause:** The Strix Halo iGPU does not reliably boost under Vulkan compute workloads. With the default `auto` power level, the GPU stays at its minimum clock (602 MHz instead of 2900 MHz) during inference. A system update or reboot resets this setting.

**Check:**

```bash
cat /sys/class/drm/card*/device/power_dpm_force_performance_level   # expect: auto (bad)
cat /sys/class/drm/card*/device/pp_dpm_sclk                          # a star next to 602Mhz confirms the problem
```

**Fix — set it and persist it with a systemd service:**

```bash
echo high | sudo tee /sys/class/drm/card*/device/power_dpm_force_performance_level
```

`/etc/systemd/system/amdgpu-perf-high.service`:

```ini
[Unit]
Description=Force amdgpu high performance level

[Service]
Type=oneshot
ExecStart=/bin/sh -c 'echo high > /sys/class/drm/card0/device/power_dpm_force_performance_level'
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable --now amdgpu-perf-high.service
```

**Measured effect (Framework Desktop, 2026, Qwen3.5-35B-A3B):** prompt processing on a short prompt rose 73.6 → 140.7 tok/s (+91%), and generation rose 27.1 → 32.0 tok/s (+18%) after the full tuning pass, most of it from this one change.

## 2. Set IOMMU to passthrough mode

**Symptom:** With `amd_iommu=off` in the kernel command line, the NPU (`/dev/accel/`) never appears. With IOMMU fully on, unified-memory GPU access carries extra overhead.

**Recommendation:** Use passthrough mode, `iommu=pt` (or `amd_iommu=pt`), in `/etc/default/grub`, then regenerate GRUB and reboot. This keeps GPU overhead low **and** keeps the NPU detectable.

```bash
sudo grub2-mkconfig -o /boot/grub2/grub.cfg
```

Do not chase the extra 1–7% prefill gain of fully disabling IOMMU. It breaks the NPU machine-wide, and it is not compatible with the general-purpose workstation role.

## 3. Watch kernel upgrades for a missing amdgpu module

**Symptom:** Inference becomes absurdly slow (roughly 1.5 tok/s on a tiny model) with no error. llama-server silently ran on the CPU because `amdgpu.ko` was missing after a kernel update.

**Cause:** A kernel update installed `kernel-core` but not `kernel-modules` / `kernel-modules-extra`.

**Fix:**

```bash
sudo dnf install -y kernel-modules-$(uname -r) kernel-modules-extra-$(uname -r)
sudo modprobe amdgpu
```

After any kernel update, confirm the GPU is visible before trusting a benchmark:

```bash
ls /dev/dri/          # expect renderD128 (and possibly renderD129)
```

## 4. Choose the backends: Vulkan (default) and ROCm (toolboxes)

Two backends exist for llama.cpp on this hardware, both measured on the reference machine:

- **Vulkan with the Mesa RADV driver** — the Fedora default path. Works with no extra setup, and is the recommended path for community forks.
- **ROCm (HIP)** — 17% to 47% faster prompt processing on Q8_K_XL quants, with a 1–5% decode loss (measured 2026-05-07 on Qwen3.6-35B-A3B, Gemma 4 26B-A4B, Gemma 4 31B). ROCm is worth it for long-context workloads where time-to-first-token matters.

Do not install ROCm natively at first. The community-standard way to get ROCm on this machine is the **kyuz0 toolboxes** — purpose-built containers for Strix Halo:

- Repository: <https://github.com/kyuz0/amd-strix-halo-toolboxes>
- They bundle llama.cpp builds for `gfx1151` on both ROCm and Vulkan, run through `toolbox` (podman).
- Their README states the platform rule directly: *always use flash attention (`-fa on`) and `--no-mmap` on Strix Halo to avoid crashes and slowdowns* — with one important exception for n-gram-table models, covered in the [flag playbook](strix-halo-llama-cpp-flag-playbook.md).

Example toolbox creation (Fedora 43+ reference, 2026):

```bash
toolbox create llama-rocm-6.4.4 \
  --image docker.io/kyuz0/amd-strix-halo-toolboxes:rocm-6.4.4 \
  -- --device /dev/dri --device /dev/kfd \
  --group-add video --group-add render --group-add sudo \
  --security-opt seccomp=unconfined
```

## 5. Storage layout

Models are large: 40–120 GB per file is normal, and one project in this package occupies about 384 GB on disk. Keep GGUF files on NVMe. The reference machine keeps its model directory on a secondary NVMe volume; anything you put on a USB or SATA drive will show up as long cold-load times.

## Verification checklist

Before loading a model, confirm all four:

```bash
cat /sys/class/drm/card*/device/power_dpm_force_performance_level   # high
cat /proc/cmdline | tr ' ' '\n' | grep -i iommu                      # iommu=pt or amd_iommu=pt
ls /dev/dri/                                                          # renderD128 present
vulkaninfo --summary 2>/dev/null | grep -i radv                      # Radeon 8060S (RADV GFX1151)
```

## Related

- [Strix Halo Hardware and Unified Memory](strix-halo-hardware-and-unified-memory.md) — why these settings decide real-world speed
- [The Reference Inference Stack](strix-halo-inference-stack.md) — what you build on this groundwork
