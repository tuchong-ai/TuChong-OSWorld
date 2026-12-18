#!/usr/bin/python3 -ISB
"""Restricted launcher for GUI applications (v3).

Landlock restricts filesystem EXECUTE to a per-profile allow-list, optionally
denies filesystem writes, and restricts TCP connect/bind.  The restriction is
inherited by all descendants.

Landlock cannot subtract the dynamic loader from an allowed library directory
(a normal ELF interpreter open needs the loader executable, and a Landlock
file rule on the loader would also permit ``ld.so /bin/sh``).  v2 used a
seccomp user-notification supervisor with CONTINUE and userspace path
strings; that is inherently racy (TOCTOU on the pathname and procfs aliases
resolving in the supervisor context).  v3 instead uses a ptrace syscall
mediator:

* the target is attached with PTRACE_SEIZE and seccomp returns
  SECCOMP_RET_TRACE for execve/execveat;
* at the trace-event stop the supervisor freezes every other tracee in its
  tree (PTRACE_INTERRUPT), reads syscall arguments from the stopped thread,
  resolves the target from the tracee's root/cwd/fd via openat2 with
  RESOLVE_NO_MAGICLINKS, and compares the resulting inode against the real
  dynamic-loader inodes (catches symlinks, hardlinks, relative paths and
  execveat AT_EMPTY_PATH file descriptors);
* magic links (``/proc/self/fd/N`` etc.) and unresolvable paths are denied;
  allowed syscalls are resumed while all other tracees stay stopped, so no
  thread or process in the guard tree can mutate the pathname between the
  check and kernel execution;
* the seccomp filter also denies process-injection / anonymous-execution
  primitives (ptrace, process_vm_*, pidfd_getfd, memfd_create, native AIO,
  io_uring, userfaultfd) and prctl(PR_SET_DUMPABLE, 1)/PR_SET_PTRACER.

Profiles live in /etc/desktop-guard/profiles.json and contain no secrets.
"""

from __future__ import annotations

import ctypes
import errno
import glob
import json
import os
import re
import signal
import struct
import sys
from pathlib import Path
from typing import Any

PROFILE_FILE = Path("/etc/desktop-guard/profiles.json")

LANDLOCK_CREATE_RULESET_VERSION = 1
LANDLOCK_RULE_PATH_BENEATH = 1
LANDLOCK_RULE_NET_PORT = 2
PR_SET_NO_NEW_PRIVS = 38

SECCOMP_SET_MODE_FILTER = 1
SECCOMP_RET_ALLOW = 0x7FFF0000
SECCOMP_RET_TRACE = 0x7FF00000
SECCOMP_RET_ERRNO = 0x00050000
AT_FDCWD = -100
AT_EMPTY_PATH = 0x1000

O_PATH = getattr(os, "O_PATH", 0o10000000)
O_CLOEXEC = getattr(os, "O_CLOEXEC", 0o2000000)
O_DIRECTORY = getattr(os, "O_DIRECTORY", 0o200000)

SYS_LANDLOCK_CREATE_RULESET = 444
SYS_LANDLOCK_ADD_RULE = 445
SYS_LANDLOCK_RESTRICT_SELF = 446
SYS_OPENAT2 = 437

ACCESS_FS_EXECUTE = 1 << 0
ACCESS_FS_WRITE_FILE = 1 << 1
ACCESS_FS_REMOVE_DIR = 1 << 4
ACCESS_FS_REMOVE_FILE = 1 << 5
ACCESS_FS_MAKE_CHAR = 1 << 6
ACCESS_FS_MAKE_DIR = 1 << 7
ACCESS_FS_MAKE_REG = 1 << 8
ACCESS_FS_MAKE_SOCK = 1 << 9
ACCESS_FS_MAKE_FIFO = 1 << 10
ACCESS_FS_MAKE_BLOCK = 1 << 11
ACCESS_FS_MAKE_SYM = 1 << 12
ACCESS_FS_REFER = 1 << 13
ACCESS_FS_TRUNCATE = 1 << 14
ACCESS_FS_WRITE_RIGHTS = (
    ACCESS_FS_WRITE_FILE
    | ACCESS_FS_REMOVE_DIR
    | ACCESS_FS_REMOVE_FILE
    | ACCESS_FS_MAKE_CHAR
    | ACCESS_FS_MAKE_DIR
    | ACCESS_FS_MAKE_REG
    | ACCESS_FS_MAKE_SOCK
    | ACCESS_FS_MAKE_FIFO
    | ACCESS_FS_MAKE_BLOCK
    | ACCESS_FS_MAKE_SYM
    | ACCESS_FS_REFER
    | ACCESS_FS_TRUNCATE
)
ACCESS_NET_BIND_TCP = 1 << 0
ACCESS_NET_CONNECT_TCP = 1 << 1

RESOLVE_NO_MAGICLINKS = 0x02
RESOLVE_IN_ROOT = 0x10

PTRACE_PEEKDATA = 2
PTRACE_CONT = 7
PTRACE_SYSCALL = 24
PTRACE_SETOPTIONS = 0x4200
PTRACE_GETEVENTMSG = 0x4201
PTRACE_GETREGSET = 0x4204
PTRACE_SETREGSET = 0x4205
PTRACE_SEIZE = 0x4206
PTRACE_INTERRUPT = 0x4207

PTRACE_O_TRACESYSGOOD = 0x00000001
PTRACE_O_TRACEFORK = 0x00000002
PTRACE_O_TRACEVFORK = 0x00000004
PTRACE_O_TRACECLONE = 0x00000008
PTRACE_O_TRACEEXEC = 0x00000010
PTRACE_O_TRACEVFORKDONE = 0x00000020
PTRACE_O_TRACESECCOMP = 0x00000080
PTRACE_O_EXITKILL = 0x00100000
PTRACE_EVENT_FORK = 1
PTRACE_EVENT_VFORK = 2
PTRACE_EVENT_CLONE = 3
PTRACE_EVENT_EXEC = 4
PTRACE_EVENT_VFORK_DONE = 5
PTRACE_EVENT_SECCOMP = 7
PTRACE_EVENT_STOP = 128
NT_PRSTATUS = 1
NT_ARM_SYSTEM_CALL = 0x404
WAIT_ALL = 0x40000000
PR_SET_PTRACER = 0x59616D61

_LOADER_BASENAME = re.compile(
    r"^(?:ld-linux.*\.so(?:\.\d+)*|ld-\d+\.so(?:\.\d+)*|ld\.so(?:\.\d+)*|ld-musl-.*\.so(?:\.\d+)*)$"
)


class GuardError(RuntimeError):
    pass


class _Iovec(ctypes.Structure):
    _fields_ = [("iov_base", ctypes.c_void_p), ("iov_len", ctypes.c_size_t)]


_LIBC = ctypes.CDLL(None, use_errno=True)
_LIBC.syscall.restype = ctypes.c_long
_LIBC.ptrace.restype = ctypes.c_long
_LIBC.ptrace.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p]
_LIBC.prctl.argtypes = [
    ctypes.c_int,
    ctypes.c_ulong,
    ctypes.c_ulong,
    ctypes.c_ulong,
    ctypes.c_ulong,
]


def _sc(nr: int, *args: Any) -> int:
    cargs = []
    for a in args:
        if a is None:
            cargs.append(ctypes.c_void_p(0))
        elif isinstance(a, bool):
            cargs.append(ctypes.c_long(int(a)))
        elif isinstance(a, int):
            cargs.append(ctypes.c_long(a))
        else:
            cargs.append(a)
    return int(_LIBC.syscall(ctypes.c_long(nr), *cargs))


def _check(value: int, what: str) -> int:
    if value < 0:
        err = ctypes.get_errno()
        raise GuardError(f"{what}: errno={err} ({os.strerror(err)})")
    return value


def _machine() -> str:
    return os.uname().machine


def _syscall_numbers() -> dict[str, int]:
    m = _machine()
    if m in ("aarch64", "arm64"):
        return {
            "execve": 221,
            "execveat": 281,
            "seccomp": 277,
            "memfd_create": 279,
            "ptrace": 117,
            "process_vm_readv": 270,
            "process_vm_writev": 271,
            "pidfd_getfd": 438,
            "process_madvise": 440,
            "prctl": 167,
            "io_setup": 0,
            "io_submit": 1,
            "io_uring_setup": 425,
            "io_uring_enter": 426,
            "io_uring_register": 427,
            "userfaultfd": 282,
            "audit_arch": 0xC00000B7,
        }
    if m in ("x86_64", "amd64"):
        return {
            "execve": 59,
            "execveat": 322,
            "seccomp": 317,
            "memfd_create": 319,
            "ptrace": 101,
            "process_vm_readv": 310,
            "process_vm_writev": 311,
            "pidfd_getfd": 438,
            "process_madvise": 440,
            "prctl": 157,
            "io_setup": 206,
            "io_submit": 209,
            "io_uring_setup": 425,
            "io_uring_enter": 426,
            "io_uring_register": 427,
            "userfaultfd": 323,
            "audit_arch": 0xC000003E,
        }
    raise GuardError(f"unsupported architecture: {m}")


def _abi() -> int:
    return _check(
        _sc(SYS_LANDLOCK_CREATE_RULESET, None, 0, LANDLOCK_CREATE_RULESET_VERSION),
        "landlock ABI",
    )


def _create_ruleset(handled_fs: int, handled_net: int) -> int:
    attr = ctypes.create_string_buffer(struct.pack("=QQ", handled_fs, handled_net))
    return _check(
        _sc(SYS_LANDLOCK_CREATE_RULESET, ctypes.cast(attr, ctypes.c_void_p), len(attr.raw), 0),
        "landlock_create_ruleset",
    )


def _add_path_rule(ruleset_fd: int, path: str, allowed: int) -> None:
    try:
        fd = os.open(path, O_PATH | O_CLOEXEC)
    except OSError:
        return
    try:
        rule = ctypes.create_string_buffer(struct.pack("=QiI", allowed, fd, 0))
        _check(
            _sc(
                SYS_LANDLOCK_ADD_RULE,
                ruleset_fd,
                LANDLOCK_RULE_PATH_BENEATH,
                ctypes.cast(rule, ctypes.c_void_p),
                0,
            ),
            f"landlock_add_rule(path={path})",
        )
    finally:
        os.close(fd)


def _add_net_rule(ruleset_fd: int, access: int, port: int) -> None:
    if port <= 0 or port > 65535:
        raise GuardError(f"invalid TCP port: {port}")
    rule = ctypes.create_string_buffer(struct.pack("=QQ", access, port))
    _check(
        _sc(
            SYS_LANDLOCK_ADD_RULE,
            ruleset_fd,
            LANDLOCK_RULE_NET_PORT,
            ctypes.cast(rule, ctypes.c_void_p),
            0,
        ),
        f"landlock_add_rule(net port={port})",
    )


def _restrict(ruleset_fd: int) -> None:
    _check(_LIBC.prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0), "prctl(PR_SET_NO_NEW_PRIVS)")
    _check(_sc(SYS_LANDLOCK_RESTRICT_SELF, ruleset_fd, 0), "landlock_restrict_self")


def _drop_to_oai() -> None:
    if os.geteuid() == 0:
        try:
            os.setgroups([])
            os.setgid(1000)
            os.setuid(1000)
        except OSError as exc:
            raise GuardError(f"cannot drop privileges to oai: {exc}") from exc
    # setuid()/setgid() clear the dumpable flag, which would make the parent
    # PTRACE_SEIZE fail with EPERM.  The supervisor needs to remain dumpable
    # for its own child only; tracees are additionally protected by the
    # seccomp deny filter and stop-the-world freeze.
    _check(_LIBC.prctl(4, 1, 0, 0, 0), "prctl(PR_SET_DUMPABLE)")


def _loader_inodes() -> set[tuple[int, int]]:
    inodes: set[tuple[int, int]] = set()
    patterns = [
        "/lib/ld-linux*.so*",
        "/lib/*-linux-gnu/ld-linux*.so*",
        "/usr/lib/ld-linux*.so*",
        "/usr/lib/*-linux-gnu/ld-linux*.so*",
        "/lib64/ld-linux*.so*",
        "/usr/lib64/ld-linux*.so*",
        "/usr/bin/ld.so*",
        "/usr/lib/ld.so*",
        "/usr/lib/*-linux-gnu/ld.so*",
        "/lib/*-linux-gnu/ld-*.so*",
        "/usr/lib/*-linux-gnu/ld-*.so*",
        "/lib/ld-musl-*.so*",
        "/usr/lib/ld-musl-*.so*",
    ]
    for pattern in patterns:
        for candidate in glob.glob(pattern):
            try:
                resolved = os.path.realpath(candidate)
                st = os.stat(resolved)
            except OSError:
                continue
            inodes.add((st.st_dev, st.st_ino))
    return inodes


# --------------------------------------------------------------------------
# seccomp BPF filter
# --------------------------------------------------------------------------

def _insn(code: int, jt: int, jf: int, k: int) -> bytes:
    return struct.pack("=HBBI", code, jt, jf, k)


def _build_filter() -> bytes:
    sc = _syscall_numbers()
    items: list[tuple[str, Any]] = []

    def label(name: str) -> None:
        items.append(("label", name))

    def op(code: int, k: int = 0) -> None:
        items.append(("op", (code, k)))

    def jmp(code: int, label_true: str, k: int, label_false: str | None = None) -> None:
        items.append(("jmp", (code, k, label_true, label_false)))

    def ret(k: int) -> None:
        op(0x06, k)

    deny = SECCOMP_RET_ERRNO | errno.EPERM
    trace = SECCOMP_RET_TRACE
    allow = SECCOMP_RET_ALLOW

    op(0x20, 4)
    jmp(0x15, "arch_ok", sc["audit_arch"])
    ret(deny)
    label("arch_ok")
    op(0x20, 0)
    jmp(0x45, "x32_bad", 0x40000000)
    jmp(0x15, "is_execve", sc["execve"])
    jmp(0x15, "is_execveat", sc["execveat"])
    for key in (
        "memfd_create",
        "ptrace",
        "process_vm_readv",
        "process_vm_writev",
        "pidfd_getfd",
        "process_madvise",
        "io_setup",
        "io_submit",
        "io_uring_setup",
        "io_uring_enter",
        "io_uring_register",
        "userfaultfd",
    ):
        jmp(0x15, "deny", sc[key])
    jmp(0x15, "is_prctl", sc["prctl"])
    ret(allow)

    label("x32_bad")
    ret(deny)
    label("deny")
    ret(deny)
    label("is_execve")
    ret(trace)
    label("is_execveat")
    ret(trace)
    label("is_prctl")
    op(0x20, 16)
    jmp(0x15, "prctl_check_arg1", 4)  # PR_SET_DUMPABLE
    jmp(0x15, "deny_late", PR_SET_PTRACER)
    ret(allow)
    label("prctl_check_arg1")
    op(0x20, 24)
    jmp(0x15, "deny_late", 1)
    ret(allow)
    label("deny_late")
    ret(deny)

    labels: dict[str, int] = {}
    out: list[bytes | None] = []
    for kind, payload in items:
        if kind == "label":
            labels[payload] = len(out)
        elif kind == "op":
            out.append(_insn(payload[0], 0, 0, payload[1]))
        else:
            out.append(None)
    for idx, (kind, payload) in enumerate(items):
        if kind != "jmp":
            continue
        code, k, ltrue, lfalse = payload
        code_idx = sum(1 for kk, _ in items[: idx + 1] if kk != "label") - 1
        jt = labels[ltrue] - (code_idx + 1)
        jf = 0 if lfalse is None else labels[lfalse] - (code_idx + 1)
        if not (0 <= jt <= 255 and 0 <= jf <= 255):
            raise GuardError(f"BPF jump out of range jt={jt} jf={jf}")
        out[code_idx] = _insn(code, jt, jf, k)
    return b"".join(x for x in out if x is not None)


def _install_exec_filter() -> None:
    sc = _syscall_numbers()
    program = _build_filter()
    prog_buf = ctypes.create_string_buffer(program)
    fprog_buf = ctypes.create_string_buffer(
        struct.pack("=H6xQ", len(program) // 8, ctypes.addressof(prog_buf))
    )
    _check(_LIBC.prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0), "prctl(PR_SET_NO_NEW_PRIVS)")
    _check(
        _sc(sc["seccomp"], SECCOMP_SET_MODE_FILTER, 0, ctypes.cast(fprog_buf, ctypes.c_void_p)),
        "seccomp(SET_MODE_FILTER)",
    )


# --------------------------------------------------------------------------
# ptrace helpers
# --------------------------------------------------------------------------

def _ptrace(req: int, pid: int, addr: int = 0, data: int = 0) -> int:
    r = _LIBC.ptrace(req, pid, ctypes.c_void_p(addr), ctypes.c_void_p(data))
    if r < 0:
        err = ctypes.get_errno()
        raise OSError(err, os.strerror(err))
    return int(r)


def _ptrace_try(req: int, pid: int, addr: int = 0, data: int = 0) -> int | None:
    try:
        return _ptrace(req, pid, addr, data)
    except OSError:
        return None


def _get_regs(pid: int) -> list[int]:
    n = 34 if _machine() in ("aarch64", "arm64") else 27
    buf = (ctypes.c_uint64 * (n + 8))()
    iov = _Iovec(ctypes.cast(buf, ctypes.c_void_p), n * 8)
    r = _LIBC.ptrace(PTRACE_GETREGSET, pid, ctypes.c_void_p(NT_PRSTATUS), ctypes.byref(iov))
    if r < 0:
        err = ctypes.get_errno()
        raise OSError(err, os.strerror(err))
    count = iov.iov_len // 8
    return [int(x) for x in buf[:count]]


def _set_regs(pid: int, vals: list[int]) -> None:
    buf = (ctypes.c_uint64 * len(vals))(*vals)
    iov = _Iovec(ctypes.cast(buf, ctypes.c_void_p), len(vals) * 8)
    r = _LIBC.ptrace(PTRACE_SETREGSET, pid, ctypes.c_void_p(NT_PRSTATUS), ctypes.byref(iov))
    if r < 0:
        err = ctypes.get_errno()
        raise OSError(err, os.strerror(err))


def _get_syscall_args(regs: list[int]) -> tuple[int, list[int]]:
    if _machine() in ("aarch64", "arm64"):
        return regs[8], [regs[i] for i in range(6)]
    return regs[15], [regs[14], regs[13], regs[12], regs[7], regs[9], regs[8]]


def _deny_syscall(pid: int, regs: list[int]) -> None:
    if _machine() in ("aarch64", "arm64"):
        regs[8] = (1 << 64) - 1
        nr_buf = (ctypes.c_int * 1)(-1)
        iov = _Iovec(ctypes.cast(nr_buf, ctypes.c_void_p), 4)
        r = _LIBC.ptrace(PTRACE_SETREGSET, pid, ctypes.c_void_p(NT_ARM_SYSTEM_CALL), ctypes.byref(iov))
        if r < 0:
            err = ctypes.get_errno()
            raise OSError(err, os.strerror(err))
    else:
        regs[15] = (1 << 64) - 1
    _set_regs(pid, regs)


def _set_return(pid: int, regs: list[int], value: int) -> None:
    if _machine() in ("aarch64", "arm64"):
        regs[0] = value & ((1 << 64) - 1)
    else:
        regs[10] = value & ((1 << 64) - 1)
    _set_regs(pid, regs)


def _read_tracee_bytes(pid: int, address: int, maxlen: int = 4096) -> bytes | None:
    if address <= 0:
        return None
    out = bytearray()
    addr = address
    while len(out) < maxlen:
        ctypes.set_errno(0)
        raw = int(_LIBC.ptrace(PTRACE_PEEKDATA, pid, ctypes.c_void_p(addr), ctypes.c_void_p(0)))
        err = ctypes.get_errno()
        if raw == -1 and err != 0:
            return bytes(out) if out else None
        word = struct.pack("=Q", raw & ((1 << 64) - 1))
        nul = word.find(b"\x00")
        if nul >= 0:
            out.extend(word[:nul])
            return bytes(out)
        out.extend(word)
        addr += 8
    return bytes(out)


def _openat2(dirfd: int, path: bytes, flags: int, resolve: int) -> int:
    how = ctypes.create_string_buffer(struct.pack("=QQQ", flags, 0, resolve))
    path_buf = ctypes.create_string_buffer(path)
    fd = int(
        _LIBC.syscall(
            ctypes.c_long(SYS_OPENAT2),
            ctypes.c_long(dirfd),
            ctypes.cast(path_buf, ctypes.c_void_p),
            ctypes.cast(how, ctypes.c_void_p),
            ctypes.c_long(24),
        )
    )
    if fd < 0:
        err = ctypes.get_errno()
        raise OSError(err, os.strerror(err))
    return fd


def _resolve_exec_inode(pid: int, nr: int, args: list[int], sc: dict[str, int]) -> tuple[int, int] | None:
    empty_path = False
    dirfd = AT_FDCWD
    if nr == sc["execveat"]:
        raw_dirfd = args[0]
        dirfd = raw_dirfd - (1 << 64) if raw_dirfd >= (1 << 63) else raw_dirfd
        path_bytes = _read_tracee_bytes(pid, args[1])
        flags = args[4]
        empty_path = bool(flags & AT_EMPTY_PATH)
    else:
        path_bytes = _read_tracee_bytes(pid, args[0])

    if path_bytes is None:
        return None
    if not path_bytes:
        if not empty_path or nr != sc["execveat"] or dirfd < 0:
            return None
        try:
            fd = os.open(f"/proc/{pid}/fd/{dirfd}", O_PATH | O_CLOEXEC)
        except OSError:
            return None
        try:
            st = os.fstat(fd)
            return (st.st_dev, st.st_ino)
        finally:
            os.close(fd)

    if b"\x00" in path_bytes:
        return None
    try:
        if path_bytes.startswith(b"/"):
            base = os.open(f"/proc/{pid}/root", O_PATH | O_DIRECTORY | O_CLOEXEC)
            resolve = RESOLVE_IN_ROOT | RESOLVE_NO_MAGICLINKS
        else:
            if dirfd == AT_FDCWD:
                base = os.open(f"/proc/{pid}/cwd", O_PATH | O_DIRECTORY | O_CLOEXEC)
            else:
                if dirfd < 0:
                    return None
                base = os.open(f"/proc/{pid}/fd/{dirfd}", O_PATH | O_DIRECTORY | O_CLOEXEC)
            resolve = RESOLVE_NO_MAGICLINKS
    except OSError:
        return None
    try:
        try:
            fd = _openat2(base, path_bytes, O_PATH | O_CLOEXEC, resolve)
        except OSError:
            return None
        try:
            st = os.fstat(fd)
            return (st.st_dev, st.st_ino)
        finally:
            os.close(fd)
    finally:
        os.close(base)


# --------------------------------------------------------------------------
# ptrace supervisor
# --------------------------------------------------------------------------

class ExecSupervisor:
    def __init__(self, initial_pid: int, loader_inodes: set[tuple[int, int]]):
        self.initial_pid = initial_pid
        self.loader_inodes = loader_inodes
        self.sc = _syscall_numbers()
        self.known: set[int] = {initial_pid}
        self.new_tids: set[int] = set()
        self.initial_status: int | None = None
        self.stop_info: dict[int, dict[str, Any]] = {}
        self.denied_logged = False
        self._killed_remaining = False
        self.vfork_waiting: set[int] = set()

    def _set_options(self, tid: int) -> None:
        opts = (
            PTRACE_O_TRACESYSGOOD
            | PTRACE_O_TRACEFORK
            | PTRACE_O_TRACEVFORK
            | PTRACE_O_TRACECLONE
            | PTRACE_O_TRACEEXEC
            | PTRACE_O_TRACEVFORKDONE
            | PTRACE_O_TRACESECCOMP
            | PTRACE_O_EXITKILL
        )
        _ptrace_try(PTRACE_SETOPTIONS, tid, 0, opts)

    def _get_eventmsg(self, tid: int) -> int:
        buf = ctypes.c_ulong(0)
        r = _LIBC.ptrace(PTRACE_GETEVENTMSG, tid, None, ctypes.byref(buf))
        return int(buf.value) if r >= 0 else 0

    def _record_exit(self, tid: int, status: int) -> None:
        self.known.discard(tid)
        self.stop_info.pop(tid, None)
        self.new_tids.discard(tid)
        self.vfork_waiting.discard(tid)
        if tid == self.initial_pid:
            self.initial_status = status

    def _classify_stop(self, tid: int, status: int) -> None:
        sig = os.WSTOPSIG(status)
        ev = status >> 16
        if ev == PTRACE_EVENT_SECCOMP:
            self.stop_info[tid] = {"kind": "seccomp", "sig": 0}
        elif ev in (PTRACE_EVENT_FORK, PTRACE_EVENT_VFORK, PTRACE_EVENT_CLONE):
            new = self._get_eventmsg(tid)
            if new:
                self.known.add(new)
                self.new_tids.add(new)
            if ev == PTRACE_EVENT_VFORK:
                self.vfork_waiting.add(tid)
            self.stop_info[tid] = {"kind": "cont", "sig": 0}
        elif ev == PTRACE_EVENT_VFORK_DONE:
            self.vfork_waiting.discard(tid)
            self.stop_info[tid] = {"kind": "cont", "sig": 0}
        elif ev == PTRACE_EVENT_EXEC:
            self.stop_info[tid] = {"kind": "cont", "sig": 0}
        elif ev == PTRACE_EVENT_STOP or tid not in self.known or tid in self.new_tids:
            self.known.add(tid)
            self.new_tids.discard(tid)
            self._set_options(tid)
            self.stop_info[tid] = {"kind": "cont", "sig": 0}
        elif sig == (signal.SIGTRAP | 0x80):
            self.stop_info[tid] = {"kind": "cont", "sig": 0}
        elif sig in (signal.SIGSTOP, signal.SIGTSTP, signal.SIGTTIN, signal.SIGTTOU):
            self.stop_info[tid] = {"kind": "cont", "sig": 0}
        else:
            self.stop_info[tid] = {"kind": "cont", "sig": sig}

    def _interrupt_running(self) -> None:
        for tid in list(self.known):
            if tid not in self.stop_info and tid not in self.vfork_waiting:
                _ptrace_try(PTRACE_INTERRUPT, tid)

    def _freeze(self, first_tid: int) -> None:
        self.known.add(first_tid)
        self.stop_info[first_tid] = {"kind": "seccomp", "sig": 0}
        self._interrupt_running()
        while True:
            # A thread blocked in vfork() is in uninterruptible kernel wait and
            # cannot execute userspace code or be ptrace-stopped until its
            # vfork child execs/exits.  Its shared memory is frozen because the
            # child is itself stopped at the seccomp/ptrace stop.
            running = self.known - set(self.stop_info) - self.vfork_waiting
            if not running:
                return
            try:
                tid, status = os.waitpid(-1, WAIT_ALL)
            except ChildProcessError:
                return
            if os.WIFEXITED(status) or os.WIFSIGNALED(status):
                self._record_exit(tid, status)
                continue
            if os.WIFSTOPPED(status):
                self._classify_stop(tid, status)
                self._interrupt_running()

    def _wait_focused(self, focused: int) -> tuple[str, int]:
        while True:
            try:
                tid, status = os.waitpid(-1, WAIT_ALL)
            except ChildProcessError:
                return ("gone", 0)
            if tid == focused:
                if os.WIFEXITED(status) or os.WIFSIGNALED(status):
                    return ("gone", status)
                if os.WIFSTOPPED(status):
                    return ("event", status)
                continue
            if os.WIFEXITED(status) or os.WIFSIGNALED(status):
                self._record_exit(tid, status)
            elif os.WIFSTOPPED(status):
                self._classify_stop(tid, status)

    def _decide_exec(self, tid: int) -> tuple[bool, str]:
        try:
            regs = _get_regs(tid)
        except OSError as exc:
            return False, f"cannot read regs: {exc}"
        nr, args = _get_syscall_args(regs)
        if nr not in (self.sc["execve"], self.sc["execveat"]):
            return True, f"non-exec nr={nr}"
        inode = _resolve_exec_inode(tid, nr, args, self.sc)
        if inode is None:
            return False, "unresolvable/racy exec path (procfs magic link, missing or inaccessible)"
        if inode in self.loader_inodes:
            return False, f"dynamic-loader inode {inode[0]}:{inode[1]}"
        return True, f"inode={inode[0]}:{inode[1]}"

    def _deny_focused(self, tid: int, reason: str) -> None:
        try:
            regs = _get_regs(tid)
            _deny_syscall(tid, regs)
        except OSError as exc:
            print(f"desktop_guard: cannot deny exec pid={tid}: {exc}", file=sys.stderr, flush=True)
            _ptrace_try(PTRACE_INTERRUPT, tid)
            return
        if not self.denied_logged:
            print(f"desktop_guard: blocked execve/execveat: {reason}", file=sys.stderr, flush=True)
            self.denied_logged = True
        _ptrace_try(PTRACE_SYSCALL, tid, 0, 0)
        pending_sig = 0
        while True:
            kind, status = self._wait_focused(tid)
            if kind == "gone":
                if status:
                    self._record_exit(tid, status)
                return
            sig = os.WSTOPSIG(status)
            ev = status >> 16
            if sig == (signal.SIGTRAP | 0x80):
                try:
                    regs = _get_regs(tid)
                    _set_return(tid, regs, -errno.EACCES)
                    self.stop_info[tid] = {"kind": "cont", "sig": pending_sig}
                except OSError:
                    self.stop_info[tid] = {"kind": "cont", "sig": pending_sig}
                return
            if ev == PTRACE_EVENT_EXEC or ev == PTRACE_EVENT_SECCOMP:
                self.stop_info[tid] = {"kind": "cont", "sig": pending_sig}
                return
            if sig == signal.SIGTRAP and ev == 0:
                _ptrace_try(PTRACE_SYSCALL, tid, 0, 0)
                continue
            pending_sig = sig
            _ptrace_try(PTRACE_SYSCALL, tid, 0, sig)

    def _allow_focused(self, tid: int) -> None:
        _ptrace_try(PTRACE_SYSCALL, tid, 0, 0)
        while True:
            kind, status = self._wait_focused(tid)
            if kind == "gone":
                if status:
                    self._record_exit(tid, status)
                return
            sig = os.WSTOPSIG(status)
            ev = status >> 16
            if ev == PTRACE_EVENT_EXEC:
                self.stop_info[tid] = {"kind": "cont", "sig": 0}
                return
            if sig == (signal.SIGTRAP | 0x80):
                self.stop_info[tid] = {"kind": "cont", "sig": 0}
                return
            if sig == signal.SIGTRAP and ev == 0:
                _ptrace_try(PTRACE_SYSCALL, tid, 0, 0)
                continue
            if ev == PTRACE_EVENT_SECCOMP:
                self.stop_info[tid] = {"kind": "cont", "sig": 0}
                return
            _ptrace_try(PTRACE_SYSCALL, tid, 0, sig)

    def _batch(self, first_tid: int) -> None:
        self._freeze(first_tid)
        seen: set[int] = set()
        while True:
            pending = [
                tid
                for tid, info in self.stop_info.items()
                if info.get("kind") == "seccomp" and tid not in seen and tid in self.known
            ]
            if not pending:
                break
            tid = pending[0]
            seen.add(tid)
            allow, detail = self._decide_exec(tid)
            if allow:
                self._allow_focused(tid)
            else:
                self._deny_focused(tid, detail)
        for tid, info in list(self.stop_info.items()):
            self.stop_info.pop(tid, None)
            if tid not in self.known:
                continue
            sig = 0 if info.get("kind") == "seccomp" else int(info.get("sig", 0))
            _ptrace_try(PTRACE_CONT, tid, 0, sig)
        self.stop_info.clear()

    def run(self) -> int:
        while self.known:
            try:
                tid, status = os.waitpid(-1, WAIT_ALL)
            except ChildProcessError:
                break
            if os.WIFEXITED(status) or os.WIFSIGNALED(status):
                self._record_exit(tid, status)
                if self.initial_status is not None and not self._killed_remaining:
                    # Do not leave unattended descendants behind after the
                    # guarded root process exits (prevents lingering code or
                    # cross-supervisor /proc attacks).
                    self._killed_remaining = True
                    for other in list(self.known):
                        try:
                            os.kill(other, signal.SIGKILL)
                        except OSError:
                            pass
                continue
            if not os.WIFSTOPPED(status):
                continue
            sig = os.WSTOPSIG(status)
            ev = status >> 16
            if ev == PTRACE_EVENT_SECCOMP:
                self._batch(tid)
                continue
            if ev in (PTRACE_EVENT_FORK, PTRACE_EVENT_VFORK, PTRACE_EVENT_CLONE):
                new = self._get_eventmsg(tid)
                if new:
                    self.known.add(new)
                    self.new_tids.add(new)
                if ev == PTRACE_EVENT_VFORK:
                    self.vfork_waiting.add(tid)
                _ptrace_try(PTRACE_CONT, tid, 0, 0)
                continue
            if ev == PTRACE_EVENT_VFORK_DONE:
                self.vfork_waiting.discard(tid)
                _ptrace_try(PTRACE_CONT, tid, 0, 0)
                continue
            if ev == PTRACE_EVENT_EXEC:
                _ptrace_try(PTRACE_CONT, tid, 0, 0)
                continue
            if tid not in self.known or tid in self.new_tids or ev == PTRACE_EVENT_STOP:
                self.known.add(tid)
                self.new_tids.discard(tid)
                self._set_options(tid)
                _ptrace_try(PTRACE_CONT, tid, 0, 0)
                continue
            if sig == (signal.SIGTRAP | 0x80):
                _ptrace_try(PTRACE_CONT, tid, 0, 0)
                continue
            if sig in (signal.SIGSTOP, signal.SIGTSTP, signal.SIGTTIN, signal.SIGTTOU):
                _ptrace_try(PTRACE_CONT, tid, 0, 0)
                continue
            _ptrace_try(PTRACE_CONT, tid, 0, sig)
        if self.initial_status is not None:
            if os.WIFEXITED(self.initial_status):
                return os.WEXITSTATUS(self.initial_status)
            if os.WIFSIGNALED(self.initial_status):
                return 128 + os.WTERMSIG(self.initial_status)
        return 0


def load_profile(name: str) -> dict[str, Any]:
    data = json.loads(PROFILE_FILE.read_text(encoding="utf-8"))
    if name not in data:
        raise GuardError(f"unknown desktop guard profile: {name}")
    return data[name]


def _clean_child_env() -> None:
    for key in list(os.environ):
        if key.startswith("PYTHON") or key.startswith("LD_"):
            os.environ.pop(key, None)
    for key in ("GCONV_PATH", "LOCPATH", "NLSPATH", "HOSTALIASES"):
        os.environ.pop(key, None)


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: desktop_guard.py PROFILE [ARGS...]", file=sys.stderr)
        return 2
    profile_name = argv[1]
    extra_args = argv[2:]
    profile = load_profile(profile_name)

    abi = _abi()
    if abi < 4:
        raise GuardError(f"Landlock ABI {abi} is too old; TCP restrictions require ABI >= 4")

    loader_inodes = _loader_inodes()
    if not loader_inodes:
        raise GuardError("cannot locate dynamic loader inodes")

    handled_fs = ACCESS_FS_EXECUTE
    if profile.get("deny_fs_writes"):
        handled_fs |= ACCESS_FS_WRITE_RIGHTS
    handled_net = ACCESS_NET_BIND_TCP | ACCESS_NET_CONNECT_TCP
    ruleset_fd = _create_ruleset(handled_fs, handled_net)

    seen: set[str] = set()
    for pattern in profile.get("allow_exec", []):
        for candidate in glob.glob(pattern):
            resolved = os.path.realpath(candidate)
            if resolved in seen or not os.path.exists(resolved):
                continue
            seen.add(resolved)
            _add_path_rule(ruleset_fd, resolved, ACCESS_FS_EXECUTE)

    for port in profile.get("allow_connect_tcp", []):
        _add_net_rule(ruleset_fd, ACCESS_NET_CONNECT_TCP, int(port))
    for port in profile.get("allow_bind_tcp", []):
        _add_net_rule(ruleset_fd, ACCESS_NET_BIND_TCP, int(port))

    target = profile["exec"]
    if isinstance(target, str):
        target = [target]
    target = list(target) + list(profile.get("append_args", [])) + extra_args
    if not target or not os.path.exists(target[0]):
        raise GuardError(f"target executable not found: {target[0] if target else '<empty>'}")

    _restrict(ruleset_fd)
    os.close(ruleset_fd)
    _drop_to_oai()
    _clean_child_env()
    _build_filter()

    sync_r, sync_w = os.pipe()
    pid = os.fork()
    if pid == 0:
        try:
            os.close(sync_w)
            os.read(sync_r, 1)
            os.close(sync_r)
            try:
                _install_exec_filter()
            except Exception as exc:  # noqa: BLE001
                print(f"desktop_guard: cannot install exec filter: {exc}", file=sys.stderr, flush=True)
                os._exit(126)
            try:
                os.execv(target[0], target)
            except BaseException as exc:  # noqa: BLE001
                print(f"desktop_guard: cannot exec target: {exc}", file=sys.stderr, flush=True)
                os._exit(127)
        finally:
            os._exit(127)
    os.close(sync_r)
    opts = (
        PTRACE_O_TRACESYSGOOD
        | PTRACE_O_TRACEFORK
        | PTRACE_O_TRACEVFORK
        | PTRACE_O_TRACECLONE
        | PTRACE_O_TRACEEXEC
        | PTRACE_O_TRACEVFORKDONE
        | PTRACE_O_TRACESECCOMP
        | PTRACE_O_EXITKILL
    )
    try:
        _ptrace(PTRACE_SEIZE, pid, 0, opts)
    except OSError as exc:
        os.close(sync_w)
        try:
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass
        try:
            os.waitpid(pid, 0)
        except ChildProcessError:
            pass
        raise GuardError(f"PTRACE_SEIZE failed: {exc}") from exc
    os.write(sync_w, b"1")
    os.close(sync_w)
    sup = ExecSupervisor(pid, loader_inodes)
    return sup.run()


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv))
    except GuardError as exc:
        print(f"desktop_guard: {exc}", file=sys.stderr)
        raise SystemExit(126)
