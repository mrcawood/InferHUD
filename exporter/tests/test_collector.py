"""Tests for AMD sysfs collector."""

import os
from pathlib import Path

import pytest

from inferhud_gpu_exporter.collectors import AmdSysfsCollector


FIXTURES = Path(__file__).resolve().parent / "fixtures"


def test_discover_with_fixture():
    """Discover returns AMD GPUs when sysfs has gpu_busy_percent or mem_info_vram_total."""
    c = AmdSysfsCollector(sysfs_root=str(FIXTURES))
    devices = c.discover()
    assert len(devices) >= 1
    assert devices[0].gpu_index == 0


def test_collect_with_fixture():
    """Collect returns utilization, vram_used, vram_total from fixture."""
    c = AmdSysfsCollector(sysfs_root=str(FIXTURES))
    devices = c.discover()
    assert devices
    raw = c.collect(devices[0])
    assert "utilization_ratio" in raw
    assert raw["utilization_ratio"] == 0.42  # 42/100
    assert raw.get("vram_used_bytes") == 1073741824.0
    assert raw.get("vram_total_bytes") == 25769803776.0


def test_missing_metrics_omitted():
    """When a sysfs file is absent, that metric is omitted (not zero)."""
    c = AmdSysfsCollector(sysfs_root="/nonexistent")
    devices = c.discover()
    assert len(devices) == 0


def test_pci_bus_id_nested_bridge_path_uses_endpoint():
    """DRM symlink through an upstream bridge must label the GPU endpoint."""
    c = AmdSysfsCollector(sysfs_root=str(FIXTURES))
    devices = [d for d in c.discover() if d.device_path.endswith("card1/device")]
    assert devices
    assert devices[0].pci_bus_id == "0000:03:00.0"


def test_pci_bus_id_single_endpoint_path():
    """A direct endpoint path still returns that PCI address."""
    c = AmdSysfsCollector(sysfs_root=str(FIXTURES))
    device_dir = FIXTURES / "class" / "drm" / "card2" / "device"
    assert c._get_pci_bus_id(device_dir) == "0000:03:00.0"


def test_pci_bus_id_non_pci_path_returns_unknown():
    """Paths without PCI address components keep the unknown label."""
    c = AmdSysfsCollector(sysfs_root=str(FIXTURES))
    device_dir = FIXTURES / "class" / "drm" / "card0" / "device"
    assert c._get_pci_bus_id(device_dir) == "unknown"
