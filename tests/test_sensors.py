import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("sensors", ROOT / "plugins/serjin.resources/metrics/discover-temperature.py")
sensors = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sensors)


class SensorSelection(unittest.TestCase):
    def device(self, root, index, name, sensors_list):
        folder = root / f"hwmon{index}"
        folder.mkdir()
        (folder / "name").write_text(name)
        for number, label, value in sensors_list:
            (folder / f"temp{number}_input").write_text(str(value))
            if label:
                (folder / f"temp{number}_label").write_text(label)
        return folder

    def test_amd_control_sensor_over_gpu_ssd_and_core(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.device(root, 0, "amdgpu", [(1, "edge", 44000)])
            self.device(root, 1, "nvme", [(1, "Composite", 33000)])
            cpu = self.device(root, 2, "k10temp", [(1, "Tdie", 45000), (2, "Tctl", 50000)])
            self.assertEqual(sensors.discover(root)["path"], str(cpu / "temp2_input"))

    def test_intel_package_over_individual_core(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cpu = self.device(root, 0, "coretemp", [(1, "Core 0", 45000), (2, "Package id 0", 51000)])
            self.assertEqual(sensors.discover(root)["path"], str(cpu / "temp2_input"))

    def test_unknown_sensor_is_not_substituted(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.device(root, 0, "acpitz", [(1, "", 0)])
            self.assertEqual(sensors.discover(root)["path"], "")

    def test_broken_and_invalid_sensors(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.device(root, 0, "k10temp", [(1, "Tctl", "broken")])
            self.device(root, 1, "coretemp", [(1, "Package id 0", 999999)])
            self.assertEqual(sensors.discover(root)["path"], "")


if __name__ == "__main__":
    unittest.main()
