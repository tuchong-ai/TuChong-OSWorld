"""Host-side HTTP guest adapter for the official OSWorld PythonController.

Security boundary (v3)
======================
The adapter exposes two clearly separated request classes:

* Model action space (official ``PythonController`` actions):
  ``/execute`` (``python -c`` only), ``/run_python`` and the
  ``/setup/execute*`` aliases.  Model Python runs inside the guest through
  ``desktop_guard.py`` profile ``osworld-controller``: Landlock denies all
  filesystem writes and TCP, the v3 ptrace/seccomp guard blocks dynamic
  loader/injection/anonymous-exec escape, and the Python target is launched
  with ``-I -S -B`` so neither cwd nor user-site hooks can run.
* Official bash-compatibility action space (``/run_bash_script``,
  ``/execute`` with ``shell=true`` or a non-Python command): disabled by
  default with HTTP 403.  Setting ``OSWORLD_ADAPTER_ALLOW_BASH=1`` explicitly
  enables the unguarded official OSWorld behaviour as a separate
  **compatibility mode** that is *not* strict GUI-only and must not carry the
  Harbor GUI-only security guarantee or be used for GUI-only evaluation.
* Read-only control-plane helpers (``/screenshot``, ``/file``,
  ``/list_directory``, ``/terminal``, ``/accessibility``, ``/platform``,
  ``/screen_size``) support the official DesktopEnv harness.  They execute
  fixed utilities as ``oai`` with a sanitized environment, never shell, and
  cannot read root-only task state.

The trusted Oracle runner used by ``run_task.py`` is a local method on the
provider (``OswDockerProvider.run_trusted_bash``); it is not an HTTP route and
is unreachable from model actions.
"""

from __future__ import annotations

import json
import os
import shlex
import subprocess
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

DISPLAY = ":1"
SHIM_PATH = "/opt/osworld_shim"
GUARD = "/usr/local/libexec/desktop_guard.py"
PYTHON = "/usr/bin/python3"
ALLOW_BASH_ENV = "OSWORLD_ADAPTER_ALLOW_BASH"
ALLOWED_PYTHON_HEADS = {"python", "python3", "/usr/bin/python3", "/usr/bin/python"}

# Model Python is launched as: python3 -I -S -B -c BOOTSTRAP <trailing args>
# with the model source supplied on stdin.  -I removes cwd/script-dir and
# ignores PYTHON* variables, -S skips site/usercustomize, -B avoids bytecode
# writes.  The shim directory is added explicitly after the isolated startup.
_CONTROLLER_BOOTSTRAP = r"""
import os, sys
_shim = "/opt/osworld_shim"
if _shim not in sys.path:
    sys.path.insert(0, _shim)
_dist = "/usr/lib/python3/dist-packages"
if os.path.isdir(_dist) and _dist not in sys.path:
    sys.path.append(_dist)
_source = sys.stdin.buffer.read().decode("utf-8")
_exec_ns = {"__name__": "__main__", "__file__": "<osworld-action>", "__builtins__": __builtins__}
exec(compile(_source, "<osworld-action>", "exec"), _exec_ns)
"""


class PolicyError(RuntimeError):
    """Request rejected by the adapter security policy (HTTP 403)."""


class AdapterServer:
    def __init__(self, container: str):
        self.container = container
        self._httpd: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None
        self.port: int | None = None
        # Serialise model execution so two guarded trees cannot run at once
        # and cross-supervisor /proc memory tampering windows cannot overlap.
        self._exec_lock = threading.Lock()
        self._screenshot_path = f"/tmp/.osw_screenshot_{uuid.uuid4().hex}.png"

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    @staticmethod
    def _bash_compat_allowed() -> bool:
        return os.environ.get(ALLOW_BASH_ENV, "").strip() == "1"

    def start(self) -> None:
        server = self

        class Handler(BaseHTTPRequestHandler):
            server_version = "OSWorldV3Adapter/1.0"

            def log_message(self, fmt, *args):
                return

            def _send(self, status: int, content_type: str, body: bytes) -> None:
                self.send_response(status)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def _json(self, obj, status: int = 200) -> None:
                self._send(status, "application/json", json.dumps(obj).encode("utf-8"))

            def _body(self) -> bytes:
                n = int(self.headers.get("Content-Length", "0") or "0")
                return self.rfile.read(n) if n else b""

            def do_GET(self):
                path = self.path.split("?", 1)[0]
                if path == "/health":
                    self._json({
                        "status": "ok",
                        "container": server.container,
                        "security_mode": "compat_bash" if server._bash_compat_allowed() else "strict_python_guard",
                    })
                elif path == "/terminal":
                    self._json({"output": ""})
                elif path == "/accessibility":
                    self._json({"AT": ""})
                elif path == "/platform":
                    self._json({"platform": "Linux"})
                elif path == "/cursor_position":
                    self._json({"x": 0, "y": 0})
                elif path == "/screenshot":
                    shot = server._screenshot_path
                    code, out, err = server.run(
                        ["env", "-i", f"DISPLAY={DISPLAY}", "HOME=/home/oai", "PATH=/usr/bin:/bin",
                         "scrot", "-o", shot],
                        timeout=30,
                    )
                    if code != 0:
                        code, out, err = server.run(
                            ["env", "-i", f"DISPLAY={DISPLAY}", "HOME=/home/oai", "PATH=/usr/bin:/bin",
                             "import", "-window", "root", shot],
                            timeout=30,
                        )
                    if code != 0:
                        self._send(500, "text/plain", (err or b"screenshot failed")[-2000:])
                        return
                    code2, png, err2 = server.run(
                        ["env", "-i", "PATH=/usr/bin:/bin", "cat", "--", shot], timeout=30
                    )
                    server.run(["env", "-i", "PATH=/usr/bin:/bin", "rm", "-f", "--", shot], timeout=10)
                    if code2 != 0 or not png:
                        self._send(500, "text/plain", (err2 or b"screenshot read failed")[-2000:])
                        return
                    self._send(200, "image/png", png)
                else:
                    self._json({"error": "not found"}, 404)

            def do_POST(self):
                path = self.path.split("?", 1)[0]
                raw = self._body()
                try:
                    if path in ("/execute", "/setup/execute", "/execute_with_verification", "/setup/execute_with_verification"):
                        data = json.loads(raw.decode("utf-8") or "{}")
                        result = server._execute(data)
                        self._json(result, 200)
                    elif path == "/run_python":
                        data = json.loads(raw.decode("utf-8") or "{}")
                        result = server._run_python(str(data.get("code", "")))
                        self._json(result, 200)
                    elif path == "/run_bash_script":
                        data = json.loads(raw.decode("utf-8") or "{}")
                        result = server._run_bash_script(data)
                        self._json(result, 200)
                    elif path == "/file":
                        qs = parse_qs(raw.decode("utf-8", "replace"))
                        fpath = (qs.get("file_path") or [""])[0]
                        if not fpath.startswith("/"):
                            self._json({"error": "file_path must be absolute"}, 400)
                            return
                        code, out, err = server.run(
                            ["env", "-i", "PATH=/usr/bin:/bin", "HOME=/home/oai", "cat", "--", fpath],
                            timeout=60,
                        )
                        if code != 0:
                            self._send(404, "text/plain", err or b"not found")
                        else:
                            self._send(200, "application/octet-stream", out)
                    elif path == "/screen_size":
                        self._json({"width": 1280, "height": 800})
                    elif path == "/list_directory":
                        data = json.loads(raw.decode("utf-8") or "{}")
                        target = str(data.get("path", "/"))
                        code, out, err = server.run(
                            ["/usr/bin/python3", "-I", "-S", "-B", "-c",
                             "import json,os,sys; p=sys.argv[1]; print(json.dumps({'path':p,'entries':sorted(os.listdir(p))}))",
                             target],
                            timeout=30,
                        )
                        if code != 0:
                            self._json({"error": err.decode("utf-8", "replace")}, 500)
                        else:
                            self._json({"directory_tree": json.loads(out.decode("utf-8"))})
                    else:
                        self._json({"error": "not found"}, 404)
                except PolicyError as exc:
                    self._json({"status": "error", "error": str(exc), "returncode": 126,
                                "output": "", "policy_denied": True}, 403)
                except Exception as exc:  # noqa: BLE001
                    self._json({"status": "error", "message": f"{type(exc).__name__}: {exc}"}, 500)

        self._httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self._httpd.server_address[1]
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        if self._httpd is not None:
            self._httpd.shutdown()
            self._httpd.server_close()
            self._httpd = None
        if self._thread is not None:
            self._thread.join(timeout=5)
            self._thread = None

    def run(self, args: list[str], *, input_bytes: bytes | None = None, timeout: float = 120,
            user: str = "oai", extra_env: dict[str, str] | None = None) -> tuple[int, bytes, bytes]:
        # Fixed environment: model actions never inherit attacker-controlled
        # host env; the guest Docker image env is fixed at build time.
        cmd = [
            "docker", "exec", "-i", "-u", user,
            "-e", f"DISPLAY={DISPLAY}", "-e", "HOME=/home/oai",
        ]
        for key, value in (extra_env or {}).items():
            if not key or "=" in key or "\x00" in key or "\x00" in value:
                continue
            cmd += ["-e", f"{key}={value}"]
        cmd += [self.container, *args]
        try:
            proc = subprocess.run(cmd, input=input_bytes, capture_output=True, timeout=timeout)
            return proc.returncode, proc.stdout, proc.stderr
        except subprocess.TimeoutExpired as exc:
            return 124, exc.stdout or b"", exc.stderr or b"timeout"

    def _run_guarded_python(self, code: str, trailing_args: list[str] | None = None) -> dict:
        # Guard launch itself is isolated (-I -S -B).  Target Python is also
        # isolated; shim path injection happens explicitly in the bootstrap.
        cmd = [
            PYTHON, "-I", "-S", "-B", GUARD, "osworld-controller",
            "-I", "-S", "-B", "-c", _CONTROLLER_BOOTSTRAP,
            *(trailing_args or []),
        ]
        with self._exec_lock:
            rc, out, err = self.run(
                cmd,
                input_bytes=code.encode("utf-8"),
                timeout=120,
                extra_env={"PYTHONDONTWRITEBYTECODE": "1"},
            )
        return {
            "status": "success" if rc == 0 else "error",
            "output": out.decode("utf-8", "replace"),
            "error": err.decode("utf-8", "replace"),
            "returncode": rc,
        }

    def _execute(self, data: dict) -> dict:
        if data.get("shell"):
            if not self._bash_compat_allowed():
                raise PolicyError(
                    "shell=true execution is disabled in strict OSWorld adapter mode; "
                    "only Python pyautogui actions are exposed"
                )
            command = str(data.get("command", ""))
            return self._compat_bash(command, timeout=int(data.get("timeout", 120) or 120))
        command = data.get("command")
        if isinstance(command, list) and len(command) >= 3 and str(command[0]) in ALLOWED_PYTHON_HEADS and str(command[1]) == "-c":
            code = str(command[2])
            trailing = [str(x) for x in command[3:]]
            return self._run_guarded_python(code, trailing)
        if not self._bash_compat_allowed():
            raise PolicyError(
                f"non-Python command {command[:2] if isinstance(command, list) else command!r} "
                "is not part of the guarded model action space"
            )
        if isinstance(command, list):
            cmd = [str(x) for x in command]
        elif isinstance(command, str):
            cmd = shlex.split(command)
        else:
            raise PolicyError("unsupported command value")
        if not cmd:
            return {"status": "success", "output": "", "error": "", "returncode": 0, "security_mode": "compat_unguarded"}
        with self._exec_lock:
            rc, out, err = self.run(cmd, timeout=int(data.get("timeout", 120) or 120))
        return {
            "status": "success" if rc == 0 else "error",
            "output": out.decode("utf-8", "replace"),
            "error": err.decode("utf-8", "replace"),
            "returncode": rc,
            "security_mode": "compat_unguarded",
        }

    def _run_python(self, code: str) -> dict:
        return self._run_guarded_python(str(code))

    def _compat_bash(self, script: str, timeout: int = 30, working_dir: str | None = None) -> dict:
        if not self._bash_compat_allowed():
            raise PolicyError(
                "bash execution is disabled in strict OSWorld adapter mode; set "
                "OSWORLD_ADAPTER_ALLOW_BASH=1 only for explicit compatibility testing "
                "(not GUI-only)"
            )
        cmd = ["bash", "-lc", script]
        extra = {}
        if working_dir and str(working_dir).startswith("/"):
            cmd = ["env", f"DISPLAY={DISPLAY}", f"HOME=/home/oai", f"PWD={working_dir}",
                   "bash", "-lc", f"cd -- {shlex.quote(str(working_dir))} && {script}"]
        with self._exec_lock:
            rc, out, err = self.run(cmd, timeout=max(1, timeout + 5), extra_env=extra)
        return {
            "status": "success" if rc == 0 else "error",
            "output": out.decode("utf-8", "replace"),
            "error": err.decode("utf-8", "replace"),
            "returncode": rc,
            "security_mode": "compat_unguarded",
        }

    def _run_bash_script(self, data: dict) -> dict:
        return self._compat_bash(
            str(data.get("script", "")),
            timeout=int(data.get("timeout", 30) or 30),
            working_dir=data.get("working_dir"),
        )
