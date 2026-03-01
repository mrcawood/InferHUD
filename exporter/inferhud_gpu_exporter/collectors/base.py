"""Base collector interface."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class GpuDevice:
    """Stable GPU device identity."""

    gpu_index: int
    pci_bus_id: str
    device_path: str


class BaseCollector(ABC):
    """Abstract GPU metrics collector."""

    @abstractmethod
    def discover(self) -> list[GpuDevice]:
        """Discover GPU devices. Returns list with stable gpu_index and pci_bus_id."""

    @abstractmethod
    def collect(self, device: GpuDevice) -> dict[str, float]:
        """Collect metrics for a device. Returns dict of metric_name -> value. Omit missing metrics."""

    def health(self) -> str:
        """Return status: ok, degraded, or failed."""
        return "ok"
