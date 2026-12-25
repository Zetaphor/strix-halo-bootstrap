# Temporary disk cache guard for Crucible

Use this optional workaround for [Crucible issue #344](https://github.com/jaedync/crucible-strix-halo/issues/344)
with the [NemoChonk profile](../strix-halo-model-nemochonk-nano.md#cache-and-memory-behavior).
It runs outside Crucible and leaves the launch flags unchanged.

**Use this only on Crucible v0.51.4 through v0.56.0.** Crucible v0.57.0 closes
issue #344. From that release the `--state-disk-gib` cap counts every cache
identity in the state folder together, and the engine removes the folders of
other identities on its own before a write that would pass the cap. On v0.57.0
and later, this timer is not needed. Stop it with the command under [Retire the
workaround](#retire-the-workaround).

## Why the disk filled

On December 22, 2026, the reference machine ran out of disk space with
`--state-disk-gib 64`. The upgrade from v0.51.4 to v0.51.6 enabled
[direct reply reuse](https://github.com/jaedync/crucible-strix-halo/pull/282).
That change gave the same model a new cache identity. The previous identity
occupied 64.1 GiB and the active one occupied 48.8 GiB. The machine ran
v0.53.0 when the disk filled.

The paged cache counted only its current identity. The reproduction in #344
left 824,160 bytes under a 500,000-byte limit on both v0.53.0 and v0.55.0.
The daily write limit regulates write volume. It cannot cap accumulated storage.

## What gets deleted

Every 15 minutes the user timer sums the sizes of the `.kvp` and `.gdp` files
under `~/.cache/crucible/states/kv_pages_v1/<identity>/`. Above 64 GiB it
removes **whole inactive identities**, starting with the least recently
modified, until the total fits or only active identities remain.

The guard checks open identity directories through `/proc` for processes
whose names start with `crucible` under the same user. It protects each open
identity, including idle sessions. It skips cleanup if it cannot confirm
an active identity or detects an unexpected cache layout. It preserves
the shared write ledger. A valid inactive cache can be lost. Switching back
to that configuration may require a fresh prefill.

This periodic check cannot enforce a hard quota. Space can run out between
checks. If all engines stop, the guard waits for an active identity before
it deletes anything.

## Install on Fedora

Use the same Linux account as Crucible. This assumes Python 3.9 or newer,
systemd user services, a private cache under the default profile path, and
a desktop notification service with `/usr/bin/notify-send` (Fedora package
`libnotify`). Use this only with a single user's native processes visible
in the same PID namespace. Containerized or renamed engines may be invisible
to the guard.

Review [the script](crucible-guard) before enabling deletion. Its constants
`ROOT`, `LIMIT` and `LOW` are independent of Crucible's flags. The free-space
check monitors the filesystem containing the user's home directory. If you
move the cache to another filesystem, adjust that check too.

Run from the repository root. These commands replace any existing files
with the same names. The persistent timer can run immediately after enablement.

```bash
install -Dm700 crucible-guard/crucible-guard ~/.local/bin/crucible-guard
install -Dm644 crucible-guard/crucible-guard.service ~/.config/systemd/user/crucible-guard.service
install -Dm644 crucible-guard/crucible-guard.timer ~/.config/systemd/user/crucible-guard.timer
systemctl --user daemon-reload
systemctl --user enable --now crucible-guard.timer
```

## Verify and troubleshoot

After the next quarter hour, check the last run and the next scheduled run.

```bash
systemctl --user list-timers --all crucible-guard.timer
systemctl --user show crucible-guard.service -p Result -p ExecMainStatus -p ExecMainStartTimestamp
journalctl -t crucible-guard -n 30 --no-pager
du -sh ~/.cache/crucible/states/kv_pages_v1/*
df -h "$HOME"
```

A successful exit can include a skipped cleanup. Read the journal for the
reason. If a `.guard-*` directory remains after an interrupted cleanup,
inspect it and the open file descriptors before attempting recovery.

Below 100 GiB free, the guard logs a warning each run and sends a critical
notification to the local desktop. It repeats the notification every six
hours until free space recovers. Check the journal over SSH. A desktop
notification does not appear in the SSH terminal.

## Retire the workaround

Run the isolated test from #344 against the candidate release. Check that
the combined page size stays within the budget across identity changes.
To stop future checks and desktop warnings, run the following command.
It leaves existing cache files in place.

```bash
systemctl --user disable --now crucible-guard.timer
```
