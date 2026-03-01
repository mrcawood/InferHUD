"""InferHUD GPU collectors."""

from .base import GpuDevice
from .amd_sysfs import AmdSysfsCollector

__all__ = ["GpuDevice", "AmdSysfsCollector"]
