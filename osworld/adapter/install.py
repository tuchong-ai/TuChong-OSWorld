"""Register the Tuchong-OSWorld provider, getter and metric with an OSWorld checkout."""

from __future__ import annotations

import os

from . import getter, metric, provider


def install() -> None:
    os.environ.setdefault("OSWORLD_RECORDING_UPDATE", "off")
    import desktop_env.desktop_env as de

    de.metrics.osw_task_verifier = metric.osw_task_verifier
    de.getters.get_osw_artifact_bundle = getter.get_osw_artifact_bundle

    original_factory = de.create_vm_manager_and_provider

    def factory(provider_name: str, region: str = None, use_proxy: bool = False):
        if str(provider_name).lower().strip() == "docker":
            return provider.OswVMManager(), provider.OswDockerProvider(region)
        return original_factory(provider_name, region, use_proxy)

    de.create_vm_manager_and_provider = factory
