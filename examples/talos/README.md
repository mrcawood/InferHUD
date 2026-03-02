# InferHUD Reference Deployment: Talos (AMD RDNA3)

Reference deployment for InferHUD on an AMD RDNA3 GPU (e.g. 7900 XTX) with the AMDGPU driver.

## What it is

A runnable Prometheus + Grafana stack with the InferHUD GPU exporter, configured for a host named `talos`. Dashboards show GPU utilization, temperature, power, and VRAM over 24h. **InferHUD Talos** is the primary dashboard for this deployment (single-GPU, fixed layout); see [../../docs/DASHBOARDS.md](../../docs/DASHBOARDS.md).

## Prerequisites

- Docker and Docker Compose
- Linux with AMDGPU driver loaded (RDNA3: 7900 XTX or similar)
- Read access to `/sys` (for GPU sysfs/hwmon)

## Quick start

From the **InferHUD project root**:

```bash
# 1. Copy env template and set a secure Grafana password
cp examples/talos/.env.example .env
# Edit .env: set GRAFANA_ADMIN_PASSWORD to a strong value

# 2. Start the stack (with Talos override for host label)
docker compose -f docker-compose.yml -f examples/talos/docker-compose.override.yml up -d

# 3. Verify
curl -s http://localhost:9090/api/v1/targets | grep -o '"health":"[^"]*"' | sort | uniq -c
# Should show targets with health "up"
```

## Verify

| Check | Command / URL |
|-------|---------------|
| Prometheus targets | http://localhost:9090/targets — all should be UP |
| GPU metrics | `curl -s http://localhost:9101/metrics \| grep inferhud_gpu` |
| Grafana | http://localhost:3001 — Dashboards → InferHUD folder. Start with **InferHUD Talos** |
| Single GPU | Talos dashboard uses fixed `gpu_index="0"`; no Host/GPU variables needed |

## Port choice

Grafana runs on **port 3001** (`GRAFANA_PORT=3001`) to avoid collisions with other Grafana instances that commonly use 3000. Configured via `.env`.

## Troubleshooting

### No GPU metrics

1. **Check sysfs**: `ls -la /sys/class/drm/card*/device/gpu_busy_percent` — if missing, AMDGPU may not expose it (kernel 4.19+).
2. **Container mounts**: Exporter needs `/sys` mounted read-only (included in base compose).
3. **Stub fallback**: If no AMD GPU is found, the exporter serves stub metrics; panels will show placeholder values.

### Prometheus targets down

- Ensure all containers are running: `docker compose ps`
- Check exporter logs: `docker logs inferhud-gpu-exporter`

### Dashboards empty

- Wait 1–2 scrape cycles (GPU scrape interval: 2s).
- Use Host variable “All” if `talos` does not appear (e.g. different hostname).

### Network panels show "No data"

node_exporter uses `network_mode: host` to report host interface stats. If Prometheus can't reach it:

1. **Check target**: http://localhost:9090/targets — is the node job UP?
2. **Override target**: Add to `.env`: `NODE_EXPORTER_TARGET=192.168.x.x:9100` (use your host's IP, e.g. from `ip addr show` or `hostname -I`).
3. **Restart**: `docker compose down && docker compose up -d`

## Files

| File | Purpose |
|------|---------|
| `.env.example` | Template for `.env` (copy to project root) |
| `docker-compose.override.yml` | Sets `INFERHUD_HOST=talos` for metrics labels |

## Screenshots

_(Add `overview.png`, `gpu-detail.png`, `inference-correlation.png` to `screenshots/` after a Talos run. See [screenshots/README.md](screenshots/README.md).)_

## Label conventions

InferHUD uses **`host`** as the canonical label for the machine. See [../../docs/LABEL_CONVENTIONS.md](../../docs/LABEL_CONVENTIONS.md).
