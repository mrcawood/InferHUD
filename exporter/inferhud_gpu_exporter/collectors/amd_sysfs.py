"""AMD GPU collector using kernel sysfs/hwmon."""

import os
import re
from pathlib import Path

from .base import BaseCollector, GpuDevice


class AmdSysfsCollector(BaseCollector):
    """Collect AMD GPU metrics from sysfs and hwmon."""

    def __init__(self, sysfs_root: str = "/sys"):
        self.sysfs_root = Path(sysfs_root)
        self._drm = self.sysfs_root / "class" / "drm"

    def discover(self) -> list[GpuDevice]:
        """Discover AMD GPUs under /sys/class/drm/cardN/device/."""
        devices: list[GpuDevice] = []
        if not self._drm.exists():
            return devices

        # card0, card1, ... (not card0-DP-1 display connectors)
        # Use 0-based sequential index so single-GPU systems show "GPU 0"
        card_pattern = re.compile(r"^card(\d+)$")
        candidates: list[tuple[int, Path, str]] = []
        for name in sorted(self._drm.iterdir()):
            if not name.is_dir():
                continue
            m = card_pattern.match(name.name)
            if not m:
                continue
            card_num = int(m.group(1))
            device_dir = name / "device"
            if not device_dir.exists():
                continue
            if not (device_dir / "gpu_busy_percent").exists() and not (
                device_dir / "mem_info_vram_total"
            ).exists():
                continue
            pci_bus_id = self._get_pci_bus_id(device_dir)
            candidates.append((card_num, device_dir, pci_bus_id))
        for gpu_index, (_, device_dir, pci_bus_id) in enumerate(sorted(candidates, key=lambda x: x[0])):
            devices.append(
                GpuDevice(
                    gpu_index=gpu_index,
                    pci_bus_id=pci_bus_id,
                    device_path=str(device_dir),
                )
            )
        return devices

    def _get_pci_bus_id(self, device_dir: Path) -> str:
        """Extract PCI bus ID from device path (e.g. 0000:03:00.0)."""
        pci_re = re.compile(r"^\d{4}:\d{2}:\d{2}\.\d$")
        try:
            real = device_dir.resolve()
            pci_parts = [part for part in real.parts if pci_re.match(part)]
            if pci_parts:
                return pci_parts[-1]
        except (OSError, ValueError):
            pass
        return "unknown"

    def collect(self, device: GpuDevice) -> dict[str, float]:
        """Read metrics from sysfs and hwmon. Omit missing values."""
        out: dict[str, float] = {}
        base = Path(device.device_path)

        # Utilization (0-100 -> 0..1 ratio)
        v = self._read_int(base / "gpu_busy_percent")
        if v is not None:
            out["utilization_ratio"] = min(1.0, max(0.0, v / 100.0))

        # VRAM
        vram_used = self._read_int(base / "mem_info_vram_used")
        vram_total = self._read_int(base / "mem_info_vram_total")
        if vram_used is not None:
            out["vram_used_bytes"] = float(vram_used)
        if vram_total is not None:
            out["vram_total_bytes"] = float(vram_total)

        # Temperature, power, fan, clocks from hwmon
        hwmon_path = self._find_hwmon(base)
        if hwmon_path:
            temp = self._read_int(hwmon_path / "temp1_input")
            if temp is not None:
                out["temperature_celsius"] = temp / 1000.0  # millidegrees
            for pname in ("power1_input", "power1_average"):
                pw = self._read_int(hwmon_path / pname)
                if pw is not None:
                    out["power_watts"] = pw / 1_000_000.0  # microwatts
                    break
            fan_rpm = self._read_int(hwmon_path / "fan1_input")
            if fan_rpm is not None:
                out["fan_speed_rpm"] = float(fan_rpm)
            # Clocks: hwmon fallback when pp_dpm not available
            for fname, key in [("freq1_input", "core_clock_hz"), ("freq2_input", "mem_clock_hz")]:
                if key not in out:
                    hz = self._read_int(hwmon_path / fname)
                    if hz is not None:
                        out[key] = float(hz)

        # pp_dpm_sclk / pp_dpm_mclk: DPM state clocks (more reliable on RDNA3)
        sclk_hz = self._parse_pp_dpm_current(base / "pp_dpm_sclk")
        if sclk_hz is not None:
            out["core_clock_hz"] = sclk_hz
        mclk_hz = self._parse_pp_dpm_current(base / "pp_dpm_mclk")
        if mclk_hz is not None:
            out["mem_clock_hz"] = mclk_hz

        return out

    def _find_hwmon(self, device_dir: Path) -> Path | None:
        """Find hwmon directory for GPU (hwmon/hwmonN/)."""
        hwmon_parent = device_dir / "hwmon"
        if not hwmon_parent.exists():
            return None
        for sub in hwmon_parent.iterdir():
            if sub.is_dir() and sub.name.startswith("hwmon"):
                return sub
        return None

    def _read_int(self, path: Path) -> int | None:
        """Read integer from file. Return None on error or missing."""
        try:
            if path.exists():
                return int(path.read_text().strip())
        except (OSError, ValueError):
            pass
        return None

    def _parse_pp_dpm_current(self, path: Path) -> float | None:
        """Parse pp_dpm_sclk or pp_dpm_mclk, return current level freq in Hz. E.g. '1: 456Mhz *' -> 456e6."""
        try:
            if not path.exists():
                return None
            text = path.read_text()
            # Find line with * (current DPM level), e.g. "1: 456Mhz *" or "2: 2371Mhz *"
            for line in text.strip().splitlines():
                if " *" in line or "*" in line[-2:]:
                    # Parse "N: XXXMhz *" -> XXX in MHz
                    parts = line.split(":")
                    if len(parts) >= 2:
                        right = parts[1].strip().replace("*", "").strip()
                        mhz_str = right.split()[0] if right else ""
                        if mhz_str and mhz_str.endswith("Mhz"):
                            mhz = int(mhz_str[:-3])
                            return float(mhz * 1_000_000)
        except (OSError, ValueError):
            pass
        return None
