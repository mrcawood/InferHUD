# InferHUD worker context (v0) — 2026-02-28

## What the worker agent needs to know (and what it does not)

### Must-know context (keep in working memory)
- **Project name:** InferHUD (Inference Heads-Up Display)
- **Project identity:** A **local inference dashboard framework**, not Talos-specific.
- **Reference deployment:** **Talos** is a *documented example* (AMD RDNA3), used to validate the AMD path and provide copy-paste configs.
- **Primary goal:** Correlate **inference activity** with **resource contention** over time (GPU util/temp/power/VRAM vs requests/tokens/queue depth).
- **Baseline stack:** **Prometheus + Grafana** from day one.
  - Host metrics: `node_exporter`
  - Optional: `cAdvisor` (container metrics; not the performance focus, but useful for sanity checks)
- **Key design choice:** A **modular GPU metrics component** that can ingest from multiple sources and vendors, while exposing a **stable, normalized** Prometheus metric schema.

### Not required for the worker agent
- Full details of the broader “local inference” program (RAG, privacy modes, ingestion pipelines, etc.).
- Media-service internals (Plex/Sonarr/etc.), except where they incidentally show contention (which we can observe via metrics rather than app knowledge).

## Core principles
- **Vendor-agnostic dashboards:** Grafana dashboards should query **InferHUD-normalized metrics**, not vendor exporter specifics.
- **Pluggable collection:** We can add AMD/NVIDIA sources later without rewriting dashboards.
- **Minimal privileges:** Read-only mounts for sysfs/hwmon where possible. Avoid privileged containers unless unavoidable.
- **Documentation-first examples:** Provide clear “reference deployments” as runnable Compose bundles.

## Integration points (minimal)
- Inference gateway/service should expose `/metrics` (Prometheus format).
- Optional: emit “events” (model load/unload, config changes) that can be rendered as Grafana annotations.

## Definitions
- **Collector:** A module that fetches metrics from a source (e.g., AMD sysfs, AMDSMI, NVIDIA DCGM).
- **Normalizer:** A mapping layer that converts source-specific counters to stable InferHUD metrics and labels.
- **Reference deployment:** A known-good, version-pinned example (Talos is the first).
