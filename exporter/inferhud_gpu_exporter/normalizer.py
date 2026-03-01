"""Map raw collector output to canonical InferHUD metrics."""

from prometheus_client.core import GaugeMetricFamily

from .collectors.base import GpuDevice

RAW_TO_CANONICAL = {
    "utilization_ratio": ("inferhud_gpu_utilization_ratio", "GPU core utilization (0..1)"),
    "temperature_celsius": ("inferhud_gpu_temperature_celsius", "GPU temperature in Celsius"),
    "power_watts": ("inferhud_gpu_power_watts", "GPU power draw in watts"),
    "vram_used_bytes": ("inferhud_gpu_vram_used_bytes", "VRAM used in bytes"),
    "vram_total_bytes": ("inferhud_gpu_vram_total_bytes", "Total VRAM in bytes"),
    "fan_speed_rpm": ("inferhud_gpu_fan_speed_rpm", "GPU fan speed in RPM"),
    "core_clock_hz": ("inferhud_gpu_core_clock_hz", "GPU core clock in Hz"),
    "mem_clock_hz": ("inferhud_gpu_mem_clock_hz", "GPU memory clock in Hz"),
}


def build_labels(device: GpuDevice, host: str, vendor: str, source: str) -> dict[str, str]:
    """Build canonical label dict."""
    return {
        "host": host,
        "vendor": vendor,
        "source": source,
        "gpu_index": str(device.gpu_index),
        "pci_bus_id": device.pci_bus_id,
    }


def raw_to_gauges(
    raw: dict[str, float],
    device: GpuDevice,
    host: str,
    vendor: str = "amd",
    source: str = "sysfs",
) -> list[tuple[str, str, dict[str, str], float]]:
    """Convert raw dict to (name, help, labels, value) tuples. Omits missing metrics."""
    labels = build_labels(device, host, vendor, source)
    out = []
    for raw_key, (canonical_name, help_text) in RAW_TO_CANONICAL.items():
        if raw_key in raw:
            out.append((canonical_name, help_text, labels, raw[raw_key]))
    return out
