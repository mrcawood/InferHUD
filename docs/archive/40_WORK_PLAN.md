# InferHUD work plan for worker agent (v0) — 2026-02-28

## Immediate milestone (MVP)
Deliver a runnable stack + first dashboard that answers:
- “What was GPU util/temp/power/VRAM over the last 24 hours?”
- “When inference throughput dropped, what resource contended?”

### Deliverables
1. `docker-compose.yml` (Prometheus + Grafana + node_exporter + inferhud-gpu-exporter)
2. Prometheus scrape config(s)
3. `inferhud-gpu-exporter` with AMD sysfs baseline collector
4. Grafana dashboards:
   - InferHUD Overview
   - GPU Detail
   - Inference Correlation (placeholder panels if app metrics not yet integrated)
5. `examples/talos/` with step-by-step docs + screenshots placeholder

### Acceptance criteria
- `inferhud-gpu-exporter` produces the canonical GPU metrics (schema minimum set)
- Prometheus scrapes all endpoints without errors
- Grafana dashboards load cleanly and show 24h trends

## Open questions (non-blocking for MVP)
These can be captured as defaults and revisited:
1. **Retention:** How long should Prometheus retain data on a single-node rig (7d, 30d, 90d)?
2. **Access model:** Is Grafana local-only, LAN-only, or Tailscale-protected?
3. **Scrape interval:** target GPU scrape 1s vs 2–5s (tradeoff: resolution vs storage).
4. **Inference metrics source:** which service is “the” inference gateway to instrument first (OpenWebUI, vLLM, llama.cpp server, etc.)?
5. **Event/annotation format:** do we emit events as Prometheus time series or push annotations through Grafana API?

## Recommended defaults (to proceed now)
- Retention: 30d
- Grafana exposure: LAN-only + optional Tailscale later
- GPU scrape interval: 2s
- Inference metrics: instrument the front-door service (gateway) first

## Backlog (future)
- Add AMD SMI enrichment collector (optional)
- Add NVIDIA DCGM collector module
- Add alerting rules (optional; keep secondary to dashboards)
- Add “contention score” panels (derived heuristics)
