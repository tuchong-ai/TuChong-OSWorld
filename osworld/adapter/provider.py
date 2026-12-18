"""Docker provider for the official OSWorld DesktopEnv harness."""

from __future__ import annotations

import json
import os
import subprocess
import time
import uuid
from pathlib import Path

from .server import AdapterServer

DISPLAY = ":1"


class OswVMManager:
    def add_vm(self, *args, **kwargs):
        return None

    def check_and_clean(self, *args, **kwargs):
        return None

    def delete_vm(self, *args, **kwargs):
        return None

    def initialize_registry(self, *args, **kwargs):
        return None

    def list_free_vms(self, *args, **kwargs):
        return []

    def occupy_vm(self, *args, **kwargs):
        return None

    def get_vm_path(self, task_id: str | None = None, **kwargs):
        return task_id or ""


def _docker(*args: str, timeout: float = 60) -> subprocess.CompletedProcess:
    return subprocess.run(["docker", *args], capture_output=True, text=True, timeout=timeout)


class OswDockerProvider:
    def __init__(self, region: str | None = None):
        self.region = region
        self.container: str | None = None
        self.server: AdapterServer | None = None
        self.task_id: str | None = None
        self.image: str | None = None
        self._server_port = 0
        here = Path(__file__).resolve()
        mapping_path = Path(os.environ.get("OSW_TASK_MAP", here.parents[1] / "task_images.json"))
        self.mapping = json.loads(mapping_path.read_text(encoding="utf-8"))

    def _resolve_image(self, path_to_vm: str) -> tuple[str, str]:
        entry = self.mapping.get(path_to_vm)
        if entry:
            return path_to_vm, entry["image"]
        # Allow passing an image tag directly for ad-hoc tests.
        return path_to_vm, path_to_vm

    def start_emulator(self, path_to_vm: str, headless: bool, os_type: str):
        self.task_id, self.image = self._resolve_image(str(path_to_vm))
        name = f"osw-demo-{self.task_id.replace('_', '-')}-{uuid.uuid4().hex[:8]}"
        self.container = name
        res = _docker(
            "run", "-d", "--name", name, "--network", "none",
            "--memory", "4g", "--cpus", "2", self.image,
        )
        if res.returncode != 0:
            raise RuntimeError(f"docker run failed for {self.image}: {res.stderr[-1000:]}")

        # Mimic Harbor's computer-1 desktop startup as the task user.
        _docker("exec", "-d", "-u", "oai", name, "bash", "-lc",
                "setsid nohup Xvfb :1 -screen 0 1280x800x24 -fbdir /var/tmp >/tmp/xvfb.log 2>&1 </dev/null &")
        for _ in range(80):
            if _docker("exec", name, "test", "-S", "/tmp/.X11-unix/X1").returncode == 0:
                break
            time.sleep(0.25)
        _docker("exec", "-d", "-u", "oai", name, "bash", "-lc",
                "DISPLAY=:1 setsid nohup startxfce4 >/tmp/xfce.log 2>&1 </dev/null &")

        deadline = time.time() + 120
        ready = False
        while time.time() < deadline:
            if _docker("exec", name, "test", "-f", "/tmp/target_app_ready").returncode == 0:
                ready = True
                break
            time.sleep(0.5)
        if not ready:
            raise TimeoutError(f"task desktop did not become ready for {self.task_id}")

        # Browser tasks: launch Chromium the same way computer-1 does (the
        # /usr/bin/chromium wrapper replaces about:blank with the app URL and
        # enters the Landlock profile).
        browser_tasks = {"task_03", "task_04"}
        if self.task_id in browser_tasks:
            _docker("exec", "-d", "-u", "oai", name, "bash", "-lc",
                    "mkdir -p /tmp/osw_chrome_profile && DISPLAY=:1 setsid nohup /usr/bin/chromium "
                    "--ignore-certificate-errors --disable-dev-shm-usage --no-sandbox --disable-gpu "
                    "--display=:1 --user-data-dir=/tmp/osw_chrome_profile --window-position=0,0 "
                    "--window-size=1280,800 --no-first-run --no-default-browser-check --disable-default-apps "
                    "--disable-dev-tools --disable-extensions --disable-infobars --test-type --lang=en-US "
                    "about:blank >/tmp/chromium.log 2>&1 </dev/null &")
            time.sleep(3)

        self.server = AdapterServer(name)
        self.server.start()
        self._server_port = self.server.port or 0

    def run_trusted_bash(self, script: str, timeout: float = 300.0, working_dir: str = "/home/oai") -> dict:
        """Trusted host-side channel for Oracle solution execution only.

        This is a local Python method, not an HTTP route, and is therefore not
        reachable from model actions or the official adapter HTTP controller.
        It runs the delivered Oracle script as the task user in the guest
        container; it is NOT part of the model action space and provides no
        GUI-only security guarantee (the script is trusted dataset code).
        """
        if not self.container:
            raise RuntimeError("container is not running")
        cmd = ["docker", "exec", "-i", "-u", "oai", "-e", f"DISPLAY={DISPLAY}", "-e", "HOME=/home/oai"]
        if working_dir:
            cmd += ["-w", str(working_dir)]
        cmd += [self.container, "bash", "-lc", script]
        try:
            proc = subprocess.run(cmd, capture_output=True, timeout=timeout)
            return {
                "status": "success" if proc.returncode == 0 else "error",
                "output": proc.stdout.decode("utf-8", "replace"),
                "error": proc.stderr.decode("utf-8", "replace"),
                "returncode": proc.returncode,
                "channel": "trusted_host_oracle",
            }
        except subprocess.TimeoutExpired as exc:
            return {
                "status": "error",
                "output": (exc.stdout or b"").decode("utf-8", "replace"),
                "error": "timeout",
                "returncode": 124,
                "channel": "trusted_host_oracle",
            }

    def get_ip_address(self, path_to_vm: str) -> str:
        if self.server is None or not self.container:
            raise RuntimeError("container is not running")
        return f"127.0.0.1:{self._server_port}:9222:8006:8080"

    def save_state(self, path_to_vm: str, snapshot_name: str):
        return None

    def revert_to_snapshot(self, path_to_vm: str, snapshot_name: str):
        self.stop_emulator(path_to_vm)
        return path_to_vm

    def stop_emulator(self, path_to_vm: str, region=None, *args, **kwargs):
        if self.server is not None:
            try:
                self.server.stop()
            finally:
                self.server = None
        if self.container:
            _docker("rm", "-f", self.container, timeout=60)
            self.container = None

    def collect_artifacts(self, paths: list[str]) -> bytes:
        if not self.container:
            raise RuntimeError("container is not running")
        rels = []
        for p in paths:
            rel = str(p).lstrip("/")
            if not rel:
                continue
            rels.append(rel)
        if not rels:
            return b""
        proc = subprocess.run(
            ["docker", "exec", self.container, "tar", "-C", "/", "-czf", "-", "--ignore-failed-read", "--", *rels],
            capture_output=True,
            timeout=120,
        )
        # GNU tar can emit a partial stream plus exit 1 for missing paths; the
        # verifier handles missing artifacts explicitly.
        return proc.stdout if proc.stdout else b""
