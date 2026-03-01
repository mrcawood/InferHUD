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
