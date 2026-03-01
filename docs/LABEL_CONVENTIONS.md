# InferHUD Label Conventions

## Canonical label for node/host identity

InferHUD uses **`host`** as the canonical label for the machine name in GPU and inference metrics.

| Label     | Use                                                                 |
|-----------|---------------------------------------------------------------------|
| **host**  | Primary: machine/host identifier (e.g. `talos`, hostname). Set via `INFERHUD_HOST`. |
| instance  | Prometheus target address; not used for filtering across hosts.     |
| node      | Optional; reserved for Kubernetes node identity if needed.          |

All `inferhud_gpu_*` and `inferhud_infer_*` metrics include the `host` label. Dashboards filter by `host=~"$host"`; the dropdown defaults to All but supports per-host selection (e.g. `talos` for the reference deployment).
