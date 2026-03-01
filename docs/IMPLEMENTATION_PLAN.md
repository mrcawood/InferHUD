# InferHUD Implementation Plan (MVP)

## Tech choices
- Exporter: Python 3.11+, prometheus_client
- Dashboard storage: JSON files (Sprint 3)
- Hostname: HOSTNAME env or /etc/hostname

## Dashboards (provisioned)
- InferHUD Glance (composite, entry point)
- Overview, GPU Detail, Inference Correlation

See docs/DASHBOARDS.md.

## Milestones
- M1: Stack skeleton ✓
- M2: GPU exporter stub ✓
- M3: AMD sysfs collector ✓
- M4: Dashboards ✓
- M5: Talos reference ✓

## Ordered tasks
T1–T14 complete. MVP delivered.
