# Security Model

The task environments are designed for guarded GUI-only evaluation. This
document describes the trust boundary, the mechanisms that enforce it, and
what is explicitly out of scope.

## Trust boundary summary

| Component | Runs as | Restriction |
|---|---|---|
| Harbor task GUI apps | `oai` | `desktop_guard.py`: Landlock EXECUTE allowlist, write/TCP restrictions where configured, seccomp `SECCOMP_RET_TRACE` exec mediation with a ptrace supervisor. |
| `task_05` archive dispatcher | `oai` (trusted, long-running) | Outside app Landlock; peer-authenticated Unix socket (`SO_PEERCRED` + executable check); spawns guarded File Roller with `python3 -I -S -B`. |
| `task_05` `.tap` helper | `oai` | Native C helper, no shell/`execve`; forwards validated create/extract requests over `/tmp/.t05_archive.sock`. |
| OSWorld strict adapter model Python | `oai` | Profile `osworld-controller`: Landlock denies filesystem writes and TCP; exec allowlist limited to `python3`/`xdotool`; seccomp denies injection/anonymous-exec; target Python starts `-I -S -B`. |
| OSWorld strict adapter bash/non-Python | — | HTTP 403; no execution route. |
| OSWorld compat bash (`OSWORLD_ADAPTER_ALLOW_BASH=1`) | `oai` | Explicit opt-in compatibility mode; **not GUI-only**. Container network is `none`; root-only task state stays root-owned. |
| Trusted Oracle runner | host Python → `docker exec -u oai` | Local provider method only, not an HTTP route; trusted dataset code. |

## Python startup isolation

All guard, helper, and root init-state Python entry points use isolated
startup (`-I -S -B` or isolated shebangs):

- `-I` ignores `PYTHON*` environment variables and excludes cwd/script dir
  from `sys.path`.
- `-S` skips `site`, so `sitecustomize`, `usercustomize`, and `.pth` files are
  never processed before the guard.
- `-B` prevents bytecode writes.
- The OSWorld strict adapter adds only the PyAutoGUI shim
  (`/opt/osworld_shim`) and system dist-packages to the bootstrap path.

## Exec guard architecture

`harbor/common/desktop_guard.py`:

1. Applies Landlock rules (EXECUTE allowlist, optional write deny, TCP
   connect/bind allowlist). Requires Landlock ABI ≥ 4.
2. Drops to `oai` and restores dumpability for the ptrace parent-child
   relationship.
3. Seizes the target with `PTRACE_SEIZE`; a seccomp filter returns
   `SECCOMP_RET_TRACE` for `execve`/`execveat` and `SECCOMP_RET_ERRNO(EPERM)` for
   `memfd_create`, `ptrace`, `process_vm_readv/writev`, `pidfd_getfd`,
   `process_madvise`, native AIO, `io_uring_*`, `userfaultfd`, and
   `prctl(PR_SET_DUMPABLE/PR_SET_PTRACER)`.
4. At a seccomp ptrace stop, freezes the guard tree (`PTRACE_INTERRUPT` on all
   other tracees; vfork parents in uninterruptible wait are recognized via
   `PTRACE_O_TRACEVFORKDONE` and handled), reads pathname/args from the stopped
   tracee, resolves the target from the tracee's root/cwd/fd with
   `openat2(..., RESOLVE_NO_MAGICLINKS)`, and compares `(dev, ino)` against
   dynamic-loader inodes; unresolvable or procfs-magic paths fail closed.
5. Denies loader/racy targets by invalidating the syscall and forcing return
   `-EACCES`; allowed calls resume with the rest of the tree stopped until
   `PTRACE_EVENT_EXEC`/syscall-exit, eliminating thread-mutation TOCTOU.
6. Kills remaining descendants when the guarded root process exits.

Per-profile allowlists live in `harbor/common/profiles.json`.

## task_05 GUi-only boundary

- LibreOffice and real Chromium are not installed in `task_05`; a harmless
  `xmessage` stub stands in for Chromium so Harbor's runtime finds its managed
  window.
- All task applications run through `desktop_guard.py`; shells/interpreters and
  TCP are denied, and direct/alias dynamic-loader execution from guarded
  processes is rejected.
- D-Bus session activation is restricted to root-owned
  `/usr/share/dbus-1/services`; user/system activation files for Thunar and
  File Roller are removed and `~/.local/share/dbus-1` is not used.
- The Thunar profile allows only the GUI apps, the native `.tap` helper/plugin,
  XFCE helpers, and runtime libraries — not `zip`/`unzip`/`mv`/`rm`/File Roller.
  Archive actions go through the dispatcher and a separate `archive-t05`
  profile.
- XFCE starts only `xfwm4`; terminal/appfinder binaries and launcher desktop
  entries are removed.

## OSWorld adapter boundary

- Default **strict** mode exposes only guarded Python `pyautogui` actions
  (`/execute` with `["python","-c",code]` and `/run_python`). Bash, shell=true,
  and non-Python commands return HTTP 403 with a `policy_denied` error.
- Official bash-capable agents need `OSWORLD_ADAPTER_ALLOW_BASH=1`. This mode
  runs unguarded `bash -lc` as `oai` and is explicitly **not GUI-only**.
- Read-only fixed-utility control-plane endpoints (`/screenshot`, `/file`,
  `/list_directory`, `/terminal`, `/accessibility`, `/platform`,
  `/screen_size`) support the official harness observations.
- The Oracle solution is executed by the host-side provider method
  `run_trusted_bash`, which is not reachable over HTTP.

## Residual boundaries

- Landlock does not restrict file reads, UDP, or `AF_UNIX`; root-only task
  state remains root-owned `700/600` and cannot be read as `oai`.
- Same-UID out-of-tree processes could in principle write `/proc/<pid>/mem` if
  they were not descendants of a guard; the adapter serializes execution and
  the guard kills unattended descendants when the root process exits.
- Kernel/LSM bypasses (memory-corruption exploits in a GUI app, kernel bugs)
  are outside the dataset-level guard.
- Compat bash mode is outside the strict GUI-only claim.
- Verified on `linux/arm64`; native `x86_64` is NOT CERTIFIED.
