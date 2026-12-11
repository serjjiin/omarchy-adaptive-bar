import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("installer", ROOT / "scripts/manage.py")
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class SnapshotRestore(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.home = Path(self.directory.name)
        self.config = self.home / "config"
        self.glass = self.home / "state/bar-glassy.lua"
        self.config.mkdir()
        self.patch = patch.multiple(installer, HOME=self.home, CONFIG=self.config,
                                    GLASS=self.glass, BACKUPS=self.home / "backups",
                                    validate_session=lambda: None, wait_ready=lambda: None,
                                    run=lambda *args, **kwargs: "")
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        self.directory.cleanup()

    def test_restore_original_and_remove_new_plugin(self):
        (self.config / "shell.json").write_text('{"bar":{"background":"none"}}')
        original = self.config / "plugins/serjin.auto-bar"
        original.mkdir(parents=True)
        (original / "Bar.qml").write_text("original")
        self.glass.parent.mkdir()
        self.glass.write_text("original glass toggle")
        backup = installer.snapshot()
        (self.config / "shell.json").write_text("modified")
        (original / "Bar.qml").write_text("modified")
        (original / "new.qml").write_text("new")
        new_plugin = self.config / "plugins/serjin.resources"
        new_plugin.mkdir()
        (new_plugin / "new.qml").write_text("new")
        self.glass.unlink()
        installer.restore_data(backup)
        self.assertEqual(json.loads((self.config / "shell.json").read_text())["bar"]["background"], "none")
        self.assertEqual((original / "Bar.qml").read_text(), "original")
        self.assertFalse((original / "new.qml").exists())
        self.assertFalse(new_plugin.exists())
        self.assertEqual(self.glass.read_text(), "original glass toggle")

    def test_absent_original_config_is_absent_after_restore(self):
        backup = installer.snapshot()
        (self.config / "shell.json").write_text("new")
        installer.restore_data(backup)
        self.assertFalse((self.config / "shell.json").exists())

    def test_incomplete_backup_does_not_remove_live_config(self):
        backup = installer.snapshot()
        (backup / "backup.json").write_text('{"schema":1,"present":["shell.json"]}')
        (self.config / "shell.json").write_text("keep me")
        with self.assertRaises(RuntimeError):
            installer.restore_data(backup)
        self.assertEqual((self.config / "shell.json").read_text(), "keep me")


if __name__ == "__main__":
    unittest.main()
