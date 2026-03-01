# InferHUD architecture (v0) — 2026-02-28

## System overview
InferHUD is a containerized observability stack for local inference rigs:

- **Prometheus** scrapes metrics
- **Grafana** visualizes and correlates
- **node_exporter** provides host metrics (CPU/RAM/disk/net)
- **inferhud-gpu-exporter** provides **normalized GPU metrics** via a pluggable collector system
- (optional) **cAdvisor** provides container-level stats

## Dashboards

| Dashboard | Purpose |
|-----------|---------|
| **InferHUD Glance** | Composite one-screen view; recommended entry point |
| InferHUD Overview | Util, temp, power, VRAM time-series |
| GPU Detail | Stat panels + combined graph |
| Inference Correlation | Placeholder for GPU vs inference metrics |

See [docs/DASHBOARDS.md](docs/DASHBOARDS.md).

## Data flow
1. Exporters expose `/metrics`
2. Prometheus scrapes exporters on a schedule (e.g., 1–5s for GPU, 5–15s for host)
3. Grafana dashboards query Prometheus with PromQL
4. Dashboards overlay:
   - GPU util/temp/power/VRAM
   - inference activity (requests/tokens/queue depth)
   - optional annotations (model load/unload)

## GPU metrics component design

### Goals
- Support multiple sources:
  - AMD sysfs (baseline; kernel-native)
  - AMD SMI (optional enrichment)
  - ROCm Device Metrics (optional enrichment)
  - NVIDIA DCGM (future)
- Export a single stable metric schema: `inferhud_gpu_*`

### Collector interface (conceptual)
Each collector implements:
- `discover() -> [GpuDevice]` (stable IDs: gpu_index, pci_bus_id)
- `collect(device) -> dict[metric_name, value]`
- `health() -> status`

### Normalization
Collectors may yield source-specific metrics; the normalizer maps them into:
- canonical names (see METRICS_SCHEMA.md)
- canonical labels:
  - `host`
  - `vendor` (amd|nvidia)
  - `source` (sysfs|amdsmi|rocm|dcgm)
  - `gpu_index`
  - `pci_bus_id` (when available)

### Failure behavior
- If an enrichment collector fails, exporter continues using baseline collector (sysfs) where possible.
- Missing metrics should be omitted, not set to zero (avoid lying).

## Inference correlation (application metrics)
The inference pipeline should expose:
- load (requests, inflight, queue depth)
- throughput (tokens/sec or tokens_total)
- latency (p50/p95 if available)
- model identity/activity (active_model gauge, load/unload events)

Grafana then provides:
- 24h GPU trend panels
- correlation panels (GPU power/util/VRAM vs tokens/sec)
- contention panels (GPU vs CPU vs disk IO)
