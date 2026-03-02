# PLANNER: Add Network Traffic to Dashboard

**Role:** PLANNER  
**Goal:** Add network traffic metrics to existing InferHUD dashboards  
**Status:** Plan only — implementation deferred until approved

---

## 1. Context

- **Current state:** Dashboards show only `inferhud_gpu_*` metrics (util, temp, power, VRAM, fan, clocks).
- **Available data:** `node_exporter` is already in the stack and exposes `node_network_*` metrics.
- **Target dashboards:** InferHUD Talos (primary), optionally Glance / Overview.

---

## 2. Data Source

| Metric | Description | Unit |
|--------|-------------|------|
| `node_network_receive_bytes_total` | Bytes received per interface | Counter |
| `node_network_transmit_bytes_total` | Bytes transmitted per interface | Counter |

**PromQL for throughput (bytes/s):**
```
rate(node_network_receive_bytes_total{device!="lo"}[5m])
rate(node_network_transmit_bytes_total{device!="lo"}[5m])
```

**Aggregate (all interfaces excluding loopback):**
```
sum(rate(node_network_receive_bytes_total{device!="lo"}[5m]))
sum(rate(node_network_transmit_bytes_total{device!="lo"}[5m]))
```

**Bits per second:** multiply by 8 and use `bytes/sec` or `decbits` unit in Grafana.

---

## 3. Design Decisions

| Decision | Options | Recommendation |
|----------|---------|----------------|
| **Which dashboard** | Talos only / Talos + Glance / All | Talos + Overview (Talos = single-node appliance; Overview = multi-host) |
| **Stat vs time-series** | Stat (current throughput) / Time-series (24h) / Both | Both: stat for "now", time-series for 24h trend |
| **Per-interface vs aggregate** | Sum all / Per device | Talos: aggregate (single host). Overview: optional per-interface with device variable |
| **Loopback** | Include / Exclude | Exclude (`device!="lo"`) |
| **Unit** | bytes/s / bits/s | bits/s (decbits) — standard for network throughput |

---

## 4. Panel Specification

### 4.1 Talos Dashboard

**New Section: Network (below existing time-series panels)**

| Panel | Type | Query | Title |
|-------|------|-------|-------|
| Rx (current) | stat | `sum(rate(node_network_receive_bytes_total{instance=~"$instance",device!="lo"}[5m]))*8` | Network Rx |
| Tx (current) | stat | `sum(rate(node_network_transmit_bytes_total{instance=~"$instance",device!="lo"}[5m]))*8` | Network Tx |
| Network Rx (24h) | timeseries | `sum(rate(node_network_receive_bytes_total{device!="lo"}[5m]))*8` | Network Receive (24h) |
| Network Tx (24h) | timeseries | `sum(rate(node_network_transmit_bytes_total{device!="lo"}[5m]))*8` | Network Transmit (24h) |

**Instance consideration:** Talos is single-node. Node exporter target: `node-exporter:9100`. Prometheus applies `instance="node-exporter:9100"`. No Host variable on Talos — use fixed `instance` or `job="node"` to target the single node-exporter. For Talos (single node), filter can be `job="node"` or omit instance if only one node target exists.

**Simplified (single node):**
```
sum(rate(node_network_receive_bytes_total{device!="lo",job="node"}[5m]))*8
sum(rate(node_network_transmit_bytes_total{device!="lo",job="node"}[5m]))*8
```

**Unit:** `decbits` (bits/sec) or `Bps` (bytes/sec). `decbits` is more readable for network (Mbit/s, Gbit/s).

### 4.2 Layout

- **Stat row:** Add 2 panels (Network Rx, Network Tx) after Mem (MHz) or on a new row.
- **Time-series row:** Add 2 panels (Network Rx 24h, Network Tx 24h) or 1 combined panel with two series.
- **Preferred:** One combined "Network (24h)" panel with Rx and Tx as two lines (legend: Rx, Tx).

---

## 5. Implementation Tasks

| # | Task | Est. | Notes |
|---|------|------|-------|
| T1 | Verify node_exporter metrics in Prometheus | 5 min | `curl localhost:9090/api/v1/query?query=node_network_receive_bytes_total` |
| T2 | Add Network Rx stat panel to Talos | 15 min | `job="node"`, `device!="lo"`, unit decbits |
| T3 | Add Network Tx stat panel to Talos | 10 min | Same pattern |
| T4 | Add Network (24h) time-series panel to Talos | 15 min | Combined Rx + Tx lines |
| T5 | (Optional) Add to Overview with instance filtering | 20 min | If multi-host |
| T6 | Update docs/DASHBOARDS.md | 5 min | Document network panels |
| T7 | Test on Talos stack | 10 min | Restart Grafana, verify data |

**Total:** ~1.5 hours

---

## 6. Risks and Mitigations

| Risk | Mitigation |
|------|------------|
| No `instance` label match | Use `job="node"` — node-exporter job has single target in our compose |
| Multiple node-exporter targets | If scaling, add Host/instance variable; for now single target is fine |
| Zero/No data | Check node-exporter is UP; `device!="lo"` may filter all if misconfigured — ensure at least one real interface exists |

---

## 7. Files to Modify

| File | Changes |
|------|---------|
| `dashboards/talos.json` | Add 2 stat panels, 1 time-series panel (or 2 separate) |
| `docs/DASHBOARDS.md` | Add Network section for Talos |

---

## 8. Approval Gate

- [x] User approves plan
- [x] Implementation complete (2026-02-28)

---

*Plan created: PLANNER role. Implemented: Talos dashboard — Network Rx, Network Tx stat panels; Network (24h) time-series.*

**Fix (network_mode: host):** node_exporter with `--path.rootfs=/host` alone reports the *container's* network (veth), not the host's main interface. Added `network_mode: host` to node-exporter and Prometheus scrape target `host.docker.internal:9100` so metrics reflect host traffic.
