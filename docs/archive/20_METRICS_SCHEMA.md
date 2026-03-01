# InferHUD metric schema (v0) — 2026-02-28

## Naming conventions
- Prefix: `inferhud_`
- Units: follow Prometheus best practices
  - temperatures in `_celsius`
  - power in `_watts`
  - ratios in `_ratio` (0..1)
  - bytes in `_bytes`
  - counters end in `_total`

## Common labels
Apply to all GPU metrics where possible:
- `host` (e.g., talos)
- `vendor` (amd|nvidia)
- `source` (sysfs|amdsmi|rocm|dcgm|stub)
- `gpu_index` (0..N-1)
- `pci_bus_id` (optional; preferred stable identifier)

## Canonical GPU metrics (minimum viable set)
Gauges:
- `inferhud_gpu_utilization_ratio`
- `inferhud_gpu_temperature_celsius`
- `inferhud_gpu_hotspot_temperature_celsius` (optional if available)
- `inferhud_gpu_power_watts`
- `inferhud_gpu_vram_used_bytes`
- `inferhud_gpu_vram_total_bytes`
- `inferhud_gpu_vram_utilization_ratio` (derived; optional)
- `inferhud_gpu_core_clock_hz` (optional)
- `inferhud_gpu_mem_clock_hz` (optional)
- `inferhud_gpu_fan_speed_rpm` or `inferhud_gpu_fan_speed_ratio` (optional)

## Inference pipeline metrics (recommended)
Counters:
- `inferhud_infer_requests_total{model, status}`
- `inferhud_infer_tokens_total{model, direction="in|out"}` (optional split)
Gauges:
- `inferhud_infer_inflight_requests{model}`
- `inferhud_infer_queue_depth{model}`
- `inferhud_infer_tokens_per_second{model}` (gauge derived at app)
- `inferhud_infer_active_model{model}` (1 if active, else 0)
Histograms (optional):
- `inferhud_infer_latency_seconds_bucket{model}`

## Host metrics (from node_exporter)
Use standard node_exporter series (do not rename):
- CPU: `node_cpu_seconds_total`
- Memory: `node_memory_*`
- Disk: `node_disk_*`, `node_filesystem_*`
- Network: `node_network_*`

## PromQL patterns (for dashboards)
- 24h GPU utilization:
  - `avg_over_time(inferhud_gpu_utilization_ratio[24h])`
- VRAM %:
  - `inferhud_gpu_vram_used_bytes / inferhud_gpu_vram_total_bytes`
- Overlay tokens/sec with GPU power:
  - `inferhud_infer_tokens_per_second` and `inferhud_gpu_power_watts`
- Identify contention windows (example heuristic):
  - High GPU util + rising queue depth:
    - `inferhud_gpu_utilization_ratio > 0.85 and inferhud_infer_queue_depth > 0`
