#!/usr/bin/env python3
"""Select a CPU sensor, never substitute a GPU, SSD or battery temperature."""
import json
from pathlib import Path

DRIVERS = {"k10temp": 0, "coretemp": 1, "zenpower": 2, "cpu_thermal": 3, "soc_thermal": 4}


def discover(root=Path("/sys/class/hwmon")):
    candidates = []
    for device in root.glob("hwmon*"):
        try:
            driver = (device / "name").read_text().strip()
            if driver not in DRIVERS:
                continue
            for source in device.glob("temp*_input"):
                label_file = source.with_name(source.name.replace("_input", "_label"))
                label = label_file.read_text().strip() if label_file.exists() else ""
                rank = 0 if label in ("Tctl", "Package id 0", "CPU") else 1 if label == "Tdie" else 2
                value = float(source.read_text().strip())
                if -20000 <= value <= 130000:
                    candidates.append((DRIVERS[driver], rank, str(source)))
        except (OSError, ValueError):
            continue
    return {"path": min(candidates)[2] if candidates else ""}


if __name__ == "__main__":
    print(json.dumps(discover()))
