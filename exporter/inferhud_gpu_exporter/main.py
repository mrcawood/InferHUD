"""InferHUD GPU exporter - Prometheus /metrics endpoint."""

import os
import time
from prometheus_client import REGISTRY, start_http_server
from prometheus_client.core import GaugeMetricFamily

from .collectors import AmdSysfsCollector
from .collectors.base import GpuDevice
from .normalizer import raw_to_gauges


HOST = os.environ.get("INFERHUD_HOST", os.environ.get("HOSTNAME", "localhost"))
PORT = int(os.environ.get("EXPORTER_PORT", "9101"))
SYSFS_ROOT = os.environ.get("SYSFS_ROOT", "/sys")


class InferHUDCollector:
    """Custom Prometheus collector: discovers GPUs, collects, yields normalized metrics."""

    def __init__(self, host: str, sysfs_root: str):
        self.host = host
        self.collector = AmdSysfsCollector(sysfs_root=sysfs_root)

    def collect(self):
        """Called on each Prometheus scrape."""
        devices = self.collector.discover()

        if not devices:
            yield from self._stub_metrics()
            return

        # Aggregate samples by metric name
        gauge_families: dict[str, GaugeMetricFamily] = {}

        for device in devices:
            raw = self.collector.collect(device)
            for name, help_text, labels, value in raw_to_gauges(
                raw, device, self.host, vendor="amd", source="sysfs"
            ):
                if name not in gauge_families:
                    label_names = ["host", "vendor", "source", "gpu_index", "pci_bus_id"]
                    gauge_families[name] = GaugeMetricFamily(name, help_text, labels=label_names)
                label_values = [
                    labels["host"], labels["vendor"], labels["source"],
                    labels["gpu_index"], labels["pci_bus_id"],
                ]
                gauge_families[name].add_metric(label_values, value)

        for gf in gauge_families.values():
            yield gf

    def _stub_metrics(self):
        """Fallback when no AMD GPU found (e.g. dev without GPU)."""
        stub = GpuDevice(
            gpu_index=0,
            pci_bus_id="0000:03:00.0",
            device_path="",
        )
        raw = {
            "utilization_ratio": 0.0,
            "temperature_celsius": 45.0,
            "power_watts": 25.0,
            "vram_used_bytes": 512 * 1024 * 1024,
            "vram_total_bytes": 24 * 1024 * 1024 * 1024,
        }
        gauge_families: dict[str, GaugeMetricFamily] = {}
        label_names = ["host", "vendor", "source", "gpu_index", "pci_bus_id"]
        for name, help_text, labels, value in raw_to_gauges(
            raw, stub, self.host, vendor="amd", source="stub"
        ):
            gf = GaugeMetricFamily(name, help_text, labels=label_names)
            gf.add_metric(
                [labels["host"], labels["vendor"], labels["source"], labels["gpu_index"], labels["pci_bus_id"]],
                value,
            )
            yield gf


def main():
    collector = InferHUDCollector(host=HOST, sysfs_root=SYSFS_ROOT)
    REGISTRY.register(collector)

    start_http_server(PORT)
    print(f"InferHUD GPU exporter listening on :{PORT}")
    while True:
        time.sleep(3600)


if __name__ == "__main__":
    main()
