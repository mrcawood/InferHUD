# InferHUD

Local inference dashboard framework. Correlate inference activity with GPU resource contention using Prometheus + Grafana.

## What it does

- **GPU metrics**: Utilization, temperature, power, VRAM, fan, clocks (AMD via sysfs/hwmon)
- **Host metrics**: node_exporter for CPU, memory, disk
- **Dashboards**: Pre-provisioned Grafana dashboards for single-GPU and multi-host setups

## Quick start (Talos reference deployment)

For an AMD RDNA3 GPU (e.g. 7900 XTX):

```bash
# 1. Copy env and set Grafana password
cp examples/talos/.env.example .env
# Edit .env: set GRAFANA_ADMIN_PASSWORD

# 2. (Linux) For network panels, add NODE_EXPORTER_TARGET=HOST_IP:9100 to .env (use hostname -I)

# 3. Start the stack
docker compose -f docker-compose.yml -f examples/talos/docker-compose.override.yml up -d

# 4. Open Grafana
# http://localhost:3001 — Dashboards → InferHUD → InferHUD Talos
```

See [examples/talos/README.md](examples/talos/README.md) for details.

## Requirements

- Docker and Docker Compose
- Linux with AMDGPU driver (AMD GPUs)
- Read access to `/sys` for GPU sysfs/hwmon

## Project structure

```
├── docker-compose.yml      # Base stack: Prometheus, Grafana, node_exporter, GPU exporter
├── prometheus/             # Prometheus config
├── grafana/                # Datasource and dashboard provisioning
├── dashboards/             # Grafana JSON dashboards
├── exporter/               # inferhud-gpu-exporter (Python, AMD sysfs)
├── examples/talos/         # Reference deployment for single-GPU Talos
└── docs/                   # Conventions, architecture, dashboards
```

## Dashboards

| Dashboard       | Use case                        |
|-----------------|---------------------------------|
| **InferHUD Talos** | Single-GPU appliance (fixed layout) |
| **InferHUD Glance** | Quick overview (Host/GPU variables) |
| **InferHUD Overview** | Time-series util, temp, power, VRAM |
| **GPU Detail**      | Stat row + combined graph       |

Full description: [docs/DASHBOARDS.md](docs/DASHBOARDS.md)

## Metrics

`inferhud_gpu_*` metrics are exposed at `:9101/metrics`. Labels: `host`, `vendor`, `source`, `gpu_index`, `pci_bus_id`. See [docs/LABEL_CONVENTIONS.md](docs/LABEL_CONVENTIONS.md).

## Development

```bash
cd exporter
python -m venv .venv
.venv/bin/pip install -r requirements.txt -r requirements-dev.txt
.venv/bin/pytest tests/ -v
```
