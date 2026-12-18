"""Official OSWorld result getter bridge."""

from __future__ import annotations


def get_osw_artifact_bundle(env, config):
    paths = config.get("paths", [])
    provider = getattr(env, "provider", None)
    if provider is None or not hasattr(provider, "collect_artifacts"):
        raise RuntimeError("Tuchong-OSWorld adapter provider does not support artifact collection")
    return provider.collect_artifacts(paths)
