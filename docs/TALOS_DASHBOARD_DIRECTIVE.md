# Directive: GPU Topology & Dashboard Correction (Talos)

## 1. Root Cause Analysis (Completed)

### Phantom GPU Rendering

| Cause | Finding | Resolution |
|-------|---------|------------|
| Stub fallback | Exporter served `source="stub"` when no GPU found; Prometheus retained it | Stub now labeled `source="stub"`; dashboards filter `source!="stub"` |
| DRM card indexing | `card1` (only physical GPU) reported as `gpu_index=1`; users expect "GPU 0" for single GPU | Collector now uses 0-based sequential index; card1 → gpu_index=0 |
| Multi-GPU assumptions | Variables and queries assumed multiple GPUs/hosts | Talos dashboard uses fixed `gpu_index="0"`, no GPU variable |
| Prometheus scrape | Single job, single target; no duplicate scrape sources | No change needed; confirmed single series per metric |

### Exporter Behavior (Verified)

- One scrape target: `inferhud-gpu-exporter:9101`
- One GPU enumerated (card1 → gpu_index=0 after fix)
- Labels: `host`, `vendor`, `source`, `gpu_index`, `pci_bus_id`

---

## 2. Query Changes Summary

| Before | After |
|--------|-------|
| `gpu_index=~"$gpu_index"` (variable) | `gpu_index="0"` (fixed for Talos) |
| Combined Util/Temp/Power on one chart | Separate panels: Util 24h, Temp 24h, Power 24h, VRAM 24h |
| No semantic color thresholds | VRAM: green <70%, yellow 70–85%, red >85%; Temp: green <75°C, yellow 75–85°C, red >85°C |
| VRAM as bytes only | VRAM as "Used / Total" + ratio % |
| Power in W only | Power in W + % of TDP (355W for 7900 XTX) |
| Power % thresholds 70/85 | Power % thresholds 80/90 (alert at >90% TDP) |
| VRAM Used (bytes only) | VRAM Used / 24 GiB with semantic thresholds (70%, 85%) |
| No Fan/Clocks | Fan (RPM), Core (MHz), Mem (MHz) when hwmon exposes them |

---

## 3. Talos Design Intent

- Single GPU inference node (AMD 7900 XTX)
- Not a multi-GPU cluster
- Not NVIDIA-based
- Dashboard reflects single-node, single-GPU appliance
