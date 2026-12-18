#!/usr/bin/python3 -ISB
"""Archive request dispatcher for task_05.

Runs as the unprivileged desktop user outside the file manager's Landlock
domain.  The native thunar-archive-plugin .tap helper sends a NUL-separated
request (action, folder, files...) over a private Unix socket; this dispatcher
validates the request strictly and spawns File Roller through desktop_guard.py
profile "archive-t05" (which can execute zip/unzip/mv/rm backends).  The
Thunar profile itself does not allow those CLI helpers, so the file manager's
"Open With -> custom command" field cannot invoke them directly.
"""

from __future__ import annotations

import os
import signal
import socket
import struct
import subprocess
import sys
from pathlib import Path

SOCKET_PATH = "/tmp/.t05_archive.sock"
HOME_ROOT = "/home/oai"
ALLOWED_ACTIONS = {"create", "extract-here", "extract-to"}
MAX_BYTES = 131072
MAX_FIELDS = 104
LOG_PATH = "/tmp/file-roller.log"
TAP_EXES = {
    "/usr/libexec/thunar-archive-plugin/file-roller.tap",
    "/usr/local/libexec/file-roller.tap",
}


def _within_home(path: str) -> bool:
    if not path or not path.startswith("/") or "\x00" in path:
        return False
    if Path(path).parts and ".." in Path(path).parts:
        return False
    real = os.path.realpath(path)
    return real == HOME_ROOT or real.startswith(HOME_ROOT + "/")


def _build_args(action: str, folder: str, files: list[str]) -> list[str] | None:
    if action == "create":
        return [f"--default-dir={folder}", "--add", "--", *files]
    if action == "extract-here":
        return [f"--extract-to={folder}", "--extract-here", "--force", "--", *files]
    if action == "extract-to":
        return [f"--default-dir={folder}", "--extract", "--", *files]
    return None


def _peer_allowed(conn: socket.socket) -> bool:
    """Only the installed thunar-archive-plugin helper (running as the task
    user) may submit archive requests; unrelated same-UID processes such as
    guarded OSWorld Python code cannot drive the dispatcher socket."""
    try:
        creds = conn.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i"))
        pid, uid, _gid = struct.unpack("=3i", creds)
    except OSError:
        return False
    if uid != os.getuid() or pid <= 0:
        return False
    try:
        exe = os.readlink(f"/proc/{pid}/exe")
    except OSError:
        return False
    if exe.endswith(" (deleted)"):
        exe = exe[: -len(" (deleted)")]
    return exe in TAP_EXES


def _open_log() -> object:
    flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW | os.O_CLOEXEC
    try:
        fd = os.open(LOG_PATH, flags, 0o600)
        return os.fdopen(fd, "ab", buffering=0)
    except OSError:
        return subprocess.DEVNULL


def _handle(conn: socket.socket) -> None:
    if not _peer_allowed(conn):
        return
    conn.settimeout(2.0)
    chunks: list[bytes] = []
    total = 0
    while True:
        try:
            chunk = conn.recv(4096)
        except OSError:
            break
        if not chunk:
            break
        total += len(chunk)
        if total > MAX_BYTES:
            conn.sendall(b"E")
            return
        chunks.append(chunk)
    data = b"".join(chunks)
    if not data.endswith(b"\x00"):
        conn.sendall(b"E")
        return
    parts = data.split(b"\x00")[:-1]
    if len(parts) < 2 or len(parts) > MAX_FIELDS:
        conn.sendall(b"E")
        return
    try:
        fields = [p.decode("utf-8") for p in parts]
    except UnicodeDecodeError:
        conn.sendall(b"E")
        return
    action, folder, files = fields[0], fields[1], fields[2:]
    if action not in ALLOWED_ACTIONS or not _within_home(folder):
        conn.sendall(b"E")
        return
    if not files or any(not _within_home(f) or not os.path.exists(f) for f in files):
        conn.sendall(b"E")
        return
    args = _build_args(action, folder, files)
    if args is None:
        conn.sendall(b"E")
        return
    env = dict(os.environ)
    env["HOME"] = HOME_ROOT
    env.setdefault("DISPLAY", ":1")
    for key in list(env):
        if key.startswith("PYTHON") or key.startswith("LD_") or key in (
            "GCONV_PATH", "LOCPATH", "NLSPATH", "HOSTALIASES",
        ):
            env.pop(key, None)
    logf = _open_log()
    try:
        subprocess.Popen(
            [
                "/usr/bin/python3",
                "-I",
                "-S",
                "-B",
                "/usr/local/libexec/desktop_guard.py",
                "archive-t05",
                *args,
            ],
            stdin=subprocess.DEVNULL,
            stdout=logf,
            stderr=subprocess.STDOUT,
            env=env,
            cwd=HOME_ROOT,
            start_new_session=True,
            close_fds=True,
        )
    except OSError as exc:
        print(f"spawn failed: {exc}", file=sys.stderr, flush=True)
        conn.sendall(b"E")
        return
    finally:
        if hasattr(logf, "close"):
            logf.close()
    conn.sendall(b"O")


def main() -> int:
    signal.signal(signal.SIGPIPE, signal.SIG_IGN)
    os.umask(0o077)
    try:
        os.unlink(SOCKET_PATH)
    except FileNotFoundError:
        pass
    srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    srv.bind(SOCKET_PATH)
    os.chmod(SOCKET_PATH, 0o600)
    srv.listen(8)
    print(f"archive dispatcher listening on {SOCKET_PATH}", flush=True)
    while True:
        try:
            conn, _ = srv.accept()
        except OSError as exc:
            if exc.errno == 4:  # EINTR
                continue
            return 0
        try:
            with conn:
                _handle(conn)
        except OSError:
            pass


if __name__ == "__main__":
    raise SystemExit(main())
