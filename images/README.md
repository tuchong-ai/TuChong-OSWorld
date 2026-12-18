# Images

`images.jsonl` lists the Docker images used by the five public tasks:

- `osworld-v3-base:1.0.0` — shared guarded desktop base
- `osw-v3-task_01:latest`
- `osw-v3-task_02:latest`
- `osw-v3-task_03:latest`
- `osw-v3-task_04:latest`
- `osw-v3-task_05:latest`

All images are `linux/arm64` (the verified architecture). Dockerfiles are in
`harbor/common/` and `harbor/tasks/*/environment/`.

The prebuilt image archive is distributed as a GitHub Release asset rather than
committed to Git:

```
images/TuChong-OSWorld-v3.1.0-images-arm64.tar.zst
```

Download it from the `v3.1.0` Release, verify its SHA-256 (also recorded in
`CHECKSUMS.sha256`), then load:

```bash
zstd -d images/TuChong-OSWorld-v3.1.0-images-arm64.tar.zst -o /tmp/tuchong-osworld-images.tar
docker load -i /tmp/tuchong-osworld-images.tar
```

Alternatively build everything from source with `cd harbor && bash build.sh`
(requires network access to `snapshot.debian.org`).
