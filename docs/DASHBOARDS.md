# InferHUD Dashboards

Provisioned Grafana dashboards (loaded from `dashboards/`) and how to use them.

## Dashboard set

| Dashboard | UID | Purpose |
|-----------|-----|---------|
| **InferHUD Talos** | `inferhud-talos` | Single-GPU appliance (e.g. AMD 7900 XTX). Fixed layout, no variables. **Start here for Talos.** |
| **InferHUD Glance** | `inferhud-glance` | Single-screen composite: key stats + 24h trend. Uses Host/GPU variables. |
| **InferHUD Overview** | `inferhud-overview` | Four time-series panels: util, temp, power, VRAM (24h) |
| **GPU Detail** | `inferhud-gpu-detail` | Stat row + combined Util/Temp/Power graph |
| **Inference Correlation** | `inferhud-inference-correlation` | Placeholder for GPU vs tokens/sec, queue depth, model load |

## InferHUD Talos (single-GPU)

The **Talos** dashboard is the recommended entry point for single-GPU reference deployments (e.g. AMD 7900 XTX on Talos). It provides:

- **Row 1**: Stat panels — Util, Temp, Power (W), Power % TDP, VRAM %, VRAM Used / 24 GiB
- **Row 2**: Optional Fan (RPM), Core (MHz), Mem (MHz) when hwmon exposes them; Network Rx, Network Tx (bytes/s from node_exporter; unit `si:B/s`)
- **Rows 3–5**: Separate 24h time-series — Util, Temp, Power, VRAM, Network (Rx + Tx)
- Fixed `gpu_index="0"`; no Host/GPU variables
- Semantic thresholds: VRAM green &lt;70%, yellow 70–85%, red &gt;85%; Temp green &lt;75°C, yellow 75–85°C, red &gt;85°C; Power % green &lt;80%, yellow 80–90%, red &gt;90%

## InferHUD Glance (composite)

The **Glance** dashboard uses Host/GPU variables. It combines:

- **Row 1**: Stat panels — GPU Utilization, Temperature, Power, VRAM Used (current values)
- **Row 2**: Time-series — Util / Temp / Power over last 24h
- **Links**: Quick navigation to Overview, GPU Detail, Inference Correlation

Use it for a quick health check; drill down via links when needed.

## Stub filtering

When no AMD GPU is found, the exporter serves fallback metrics with `source="stub"`. Dashboards exclude these by default (`source!="stub"`) so only real GPU data is shown.

## Common variables

All dashboards expose:

| Variable | Description |
|----------|-------------|
| **Host** | Filter by `host` label (e.g. `talos`). Default: All |
| **GPU** | Filter by `gpu_index`. Default: All |

These use the canonical `host` label (see [LABEL_CONVENTIONS.md](LABEL_CONVENTIONS.md)).

## Provisioning

Dashboards are provisioned from `dashboards/*.json` via Grafana file provisioning:

- Provider: `grafana/provisioning/dashboards/default.yml`
- Path: `/var/lib/grafana/dashboards` (mounted from `./dashboards`)
- Folder: InferHUD

Restart Grafana or wait for the 30s scan interval to pick up new dashboards.

## Network units

Network Rx/Tx use custom unit `si:B/s` for bytes per second with SI scaling (B/s, KB/s, MB/s). If this displays oddly, switch to byte/sec (SI) in the panel Unit picker; Grafana saves that as `decBps`.
