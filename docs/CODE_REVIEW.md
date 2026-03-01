# InferHUD Code Review

Review date: 2026-02-28

## Scope

- Exporter (Python, AMD sysfs collector)
- Grafana dashboards and provisioning
- Docker Compose stack
- Documentation

---

## Code Review Findings

### 1. Exporter (`exporter/inferhud_gpu_exporter/`)

| Area | Status | Notes |
|------|--------|-------|
| **main.py** | ✓ | Clean collector registration, stub fallback with `source="stub"` |
| **amd_sysfs.py** | ✓ | 0-based gpu_index, optional fan/clocks from hwmon |
| **normalizer.py** | ✓ | Canonical metric mapping, omits missing keys |
| **base.py** | ✓ | Simple device dataclass, ABC for collectors |

**Notes:**

- Stub metrics correctly labeled `source="stub"`; dashboards filter via `source!="stub"`.
- `SYSFS_ROOT` env override allows testing with fixtures.
- `_read_int` returns `None` for missing files; collector omits those metrics (no zeros).

### 2. Dashboards

| Dashboard | Status | Notes |
|-----------|--------|-------|
| **talos.json** | ✓ | Single-GPU, fixed `gpu_index="0"`, semantic thresholds |
| **glance.json** | ✓ | Host/GPU variables, stub filter |
| **overview.json** | ✓ | Four 24h panels |
| **gpu-detail.json** | ✓ | Stat + graph |
| **inference-correlation.json** | ⚠ | Placeholder; no inference metrics yet |

**talos.json specifics:**

- Power % TDP: 355W (7900 XTX), thresholds 80/90%.
- VRAM: 70/85% semantic thresholds; VRAM Used with 24 GiB byte thresholds.
- Fan, Core, Mem: neutral (green) thresholds; show "No data" when hwmon absent.
- `textMode: "value"` to avoid displaying full metric string in stat panels.

### 3. Docker & Config

| Component | Status | Notes |
|-----------|--------|-------|
| **docker-compose.yml** | ✓ | Prometheus, Grafana, node-exporter, inferhud-gpu-exporter |
| **prometheus.yml** | ✓ | 2s GPU scrape interval |
| **Grafana provisioning** | ✓ | Datasource uid `prometheus`; dashboard folder InferHUD |

### 4. Tests

| Test | Status |
|------|--------|
| test_discover_with_fixture | ✓ |
| test_collect_with_fixture | ✓ |
| test_missing_metrics_omitted | ✓ |

Fixtures use `card0` with `gpu_busy_percent=42`, VRAM 1GiB/24GiB.

---

## Documentation Review

| Doc | Status | Notes |
|-----|--------|-------|
| **README.md** | ✓ | Root entry point, quick start |
| **examples/talos/README.md** | ✓ | Prereqs, quick start, troubleshooting |
| **docs/DASHBOARDS.md** | ✓ | Dashboard list, Talos details, provisioning |
| **docs/LABEL_CONVENTIONS.md** | ✓ | host vs instance |
| **docs/TALOS_DASHBOARD_DIRECTIVE.md** | ✓ | Root cause, query changes |

### Gaps addressed

- Root README created (was missing).
- Talos README correctly points to InferHUD Talos as primary dashboard.
- Screenshots README notes placeholder; user captures screenshots post-run.

---

## Pre-Commit Checklist

- [x] `.env` in `.gitignore` (secrets)
- [x] `.venv` in `.gitignore`
- [x] No hardcoded credentials
- [x] Tests pass
- [x] Dashboard JSON valid (`python -c "import json; json.load(open('dashboards/talos.json'))"`)
- [ ] Confirm no unintentional files (e.g. `.env`, `assets/`) in commit
- [ ] Consider adding `examples/talos/screenshots/*.png` to `.gitignore` if excluding captures

---

## Commit Preparation

```bash
# Review what will be committed (excluding .gitignore'd files)
git status

# Stage all
git add .

# Verify .env is NOT staged
git status
# .env should not appear

# Commit
git commit -m "feat: InferHUD MVP - GPU metrics exporter, Prometheus/Grafana stack, Talos dashboard

- AMD sysfs collector: util, temp, power, VRAM, fan, clocks
- Single-GPU Talos dashboard with semantic thresholds
- Stub fallback (source=stub) for dev without GPU
- examples/talos/ reference deployment"
```

---

## Recommendations

1. **Power TDP**: Talos dashboard hardcodes 355W. Consider env/config if other GPUs are added.
2. **Inference Correlation**: Dashboard is placeholder; implement when inference metrics exist.
3. **Planning docs**: Archived to `docs/archive/` (00_CONTEXT.md, 10_ARCHITECTURE.md, etc.).
