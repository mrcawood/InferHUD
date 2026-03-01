# Reference deployment: Talos (AMD RDNA3) — 2026-02-28

## Purpose
Talos is a **reference deployment** used to validate InferHUD’s AMD GPU baseline collector and provide runnable example configs.

## Assumptions
- Linux host with AMDGPU driver loaded (RDNA3: 7900 XTX)
- Prometheus + Grafana deployed via Docker Compose
- The GPU metrics exporter reads from sysfs/hwmon (read-only)

## Baseline AMD metric sources (sysfs)
AMDGPU exports key counters via sysfs. In particular:
- `gpu_busy_percent` for utilization
- `mem_info_vram_used` / `mem_info_vram_total` for VRAM usage and capacity

These are documented by the kernel AMDGPU interface. See:
- AMDGPU docs: gpu busy percent ([kernel.org](https://www.kernel.org/doc/html/v4.20/gpu/amdgpu.html))
- VRAM info nodes ([docs.kernel.org](https://docs.kernel.org/gpu/amdgpu/driver-misc.html))

## Thermal and power (hwmon)
Temperature and power are typically available through hwmon entries for the GPU.
The exporter should:
- discover the correct hwmon directory at startup
- read standard hwmon files (read-only)
- expose values via `inferhud_gpu_temperature_celsius` and `inferhud_gpu_power_watts`

Kernel docs for thermal interfaces:
- AMDGPU thermal controls ([docs.kernel.org](https://docs.kernel.org/gpu/amdgpu/thermal.html))

## Compose-level notes
- Mount read-only:
  - `/sys/class/drm`
  - `/sys/class/hwmon`
- Avoid privileged mode unless required.
- Scrape interval suggestions:
  - GPU exporter: 1–2s
  - node_exporter: 5–15s

## What “done” looks like on Talos
- Grafana dashboard shows:
  - GPU util/temp/power/VRAM over 24h
  - Inference activity overlay (once app metrics exist)
- Ability to visually correlate:
  - model load/unload → VRAM changes
  - throughput changes → power/utilization changes
