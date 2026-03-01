# InferHUD PROGRESS

## Project Summary
InferHUD is a local inference dashboard framework. Correlate inference activity with GPU resource contention. Stack: Prometheus + Grafana + node_exporter + inferhud-gpu-exporter. AMD sysfs baseline collector first; Talos (RDNA3) reference deployment.

## Current Phase
Implementation

## Current State
- Sprint 1–4 complete: full stack, AMD collector, dashboards, Talos reference
- examples/talos/: README, .env.example, docker-compose.override.yml, screenshots/
- Credentials via .env; GRAFANA_PORT variable; dashboard host/gpu_index variables
- docs/LABEL_CONVENTIONS.md: host vs instance vs node
- InferHUD Glance: composite one-screen dashboard; docs/DASHBOARDS.md

## Approval Status
Awaiting user approval

## Key Decisions
- Python for exporter; prometheus_client
- 30d retention, 2s GPU scrape
- Read-only /sys mount for collector
- Missing metrics omitted (not zero)

## Active Tasks
- [x] T1–T5: Stack + exporter stub
- [x] T6–T8: AMD sysfs collector + normalizer
- [x] T9–T12: Grafana dashboards
- [x] T13–T14: examples/talos/

## Technical Context
- Repo: /home/mcawood/projects/InferHUD
- Commands: `docker compose up -d`, `curl localhost:9090/api/v1/targets`, `curl localhost:9101/metrics`
- Grafana: http://localhost:3001 (admin / GRAFANA_ADMIN_PASSWORD from .env)

## Recent Changes (Today)
- InferHUD Glance dashboard (composite); docs/DASHBOARDS.md
- Sprint 4: examples/talos/; credentials, port var, dashboard variables

## Proposed Next Step (Requires Approval)
- NextRole: —
- MVP complete. Backlog: AMD SMI enrichment, NVIDIA DCGM, alerting, contention panels.

Status: Awaiting user approval.
