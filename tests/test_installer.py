import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import subprocess
import sys
import os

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
        self.commands = []
        self.receipt = self.home / "state/installation.json"
        self.patch = patch.multiple(installer, HOME=self.home, CONFIG=self.config,
                                    GLASS=self.glass, BACKUPS=self.home / "backups",
                                    RECEIPT=self.receipt,
                                    validate_session=lambda: None, wait_ready=lambda: None,
                                    run=self.command)
        self.patch.start()

    def command(self, *args, **kwargs):
        self.commands.append(args)
        if args[:3] == ("omarchy", "bar", "use"):
            config = installer.load_config()
            config.setdefault("bar", {})["id"] = args[3]
            installer.write_json(self.config / "shell.json", config)
        elif args[:3] == ("omarchy", "bar", "background"):
            config = installer.load_config()
            config.setdefault("bar", {})["background"] = args[3]
            installer.write_json(self.config / "shell.json", config)
        elif args[:3] == ("omarchy", "bar", "put"):
            config = installer.load_config()
            config.setdefault("bar", {}).setdefault("layout", {}).setdefault("right", []).insert(0, {"id": args[3]})
            installer.write_json(self.config / "shell.json", config)
        return "4.6.1" if args == ("omarchy", "version") else ""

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

    def initial_config(self):
        config = {"bar": {"background": "none", "layout": {
            "center": [{"id": "omarchy.clock", "format": "HH:mm"}],
            "right": [{"id": "omarchy.tray"}, {"id": "omarchy.power"}]}},
            "dock": {"position": "bottom"}}
        installer.write_json(self.config / "shell.json", config)
        return config

    def test_first_install_and_without_metrics(self):
        self.initial_config()
        installer.install(metrics=False)
        config = installer.load_config()
        self.assertEqual(config["bar"]["id"], "serjin.auto-bar")
        self.assertFalse(installer.has_widget(config, "serjin.resources"))
        self.assertFalse((self.config / "plugins/serjin.resources").exists())
        self.assertTrue(self.receipt.exists())

    def test_update_preserves_dragged_metrics_position_and_initial_snapshot(self):
        self.initial_config()
        installer.install()
        initial = json.loads(self.receipt.read_text())["initialBackup"]
        config = installer.load_config()
        config["bar"]["layout"]["right"].pop(0)
        config["bar"]["layout"]["centerBegin"] = [{"id": "serjin.resources"}]
        installer.write_json(self.config / "shell.json", config)
        self.commands.clear()
        installer.install()
        self.assertEqual(installer.load_config(), config)
        self.assertEqual(json.loads(self.receipt.read_text())["initialBackup"], initial)
        self.assertFalse(any(args[:3] == ("omarchy", "bar", "put") for args in self.commands))

    def test_failed_install_rolls_back_before_returning_error(self):
        original = self.initial_config()
        command = self.command
        def failing(*args, **kwargs):
            if args[:3] == ("omarchy", "bar", "use"):
                raise subprocess.CalledProcessError(1, args)
            return command(*args, **kwargs)
        with patch.object(installer, "run", failing):
            with self.assertRaises(subprocess.CalledProcessError):
                installer.install()
        self.assertEqual(installer.load_config(), original)
        self.assertFalse((self.config / "plugins/serjin.auto-bar").exists())

    def test_keyboard_interrupt_also_restores_previous_files(self):
        original = self.initial_config()
        command = self.command
        def interrupt(*args, **kwargs):
            if args[:3] == ("omarchy", "bar", "use"):
                raise KeyboardInterrupt()
            return command(*args, **kwargs)
        with patch.object(installer, "run", interrupt):
            with self.assertRaises(KeyboardInterrupt):
                installer.install()
        self.assertEqual(installer.load_config(), original)

    def test_uninstall_removes_only_project_and_preserves_new_user_edits(self):
        self.initial_config()
        installer.install()
        config = installer.load_config()
        config["bar"]["layout"]["center"][0]["format"] = "HH:mm:ss"
        installer.write_json(self.config / "shell.json", config)
        installer.uninstall()
        restored = installer.load_config()
        self.assertNotIn("id", restored["bar"])
        self.assertEqual(restored["bar"]["background"], "none")
        self.assertEqual(restored["bar"]["layout"]["center"][0]["format"], "HH:mm:ss")
        self.assertEqual(restored["bar"]["layout"]["right"], [{"id": "omarchy.tray"}, {"id": "omarchy.power"}])
        self.assertEqual(restored["dock"], {"position": "bottom"})
        self.assertFalse(self.receipt.exists())
        self.assertFalse((self.config / "plugins/serjin.auto-bar").exists())
        self.assertFalse((self.config / "plugins/serjin.resources").exists())

    def test_check_is_read_only(self):
        original = self.initial_config()
        with patch.object(installer, "preflight"), patch.object(installer, "snapshot") as snapshot, patch.object(sys, "argv", ["manage.py", "check"]):
            installer.main()
        snapshot.assert_not_called()
        self.assertEqual(installer.load_config(), original)
        self.assertNotIn(("hyprctl", "reload"), self.commands)
        self.assertNotIn(("omarchy", "restart", "shell"), self.commands)

    def test_restore_latest_selects_backup_before_creating_recovery_snapshot(self):
        original = self.initial_config()
        first = installer.snapshot()
        config = installer.load_config()
        config["bar"]["background"] = "opaque"
        installer.write_json(self.config / "shell.json", config)
        with patch.object(installer, "preflight"), patch.object(sys, "argv", ["manage.py", "restore"]):
            installer.main()
        self.assertEqual(installer.load_config(), original)
        self.assertNotEqual(installer.latest_backup(), first)

    def test_restore_can_recover_a_broken_live_json_file(self):
        original = self.initial_config()
        installer.snapshot()
        (self.config / "shell.json").write_text("broken live json")
        with patch.object(installer, "preflight") as preflight, patch.object(sys, "argv", ["manage.py", "restore"]):
            installer.main()
        self.assertFalse(preflight.call_args.kwargs["configuration"])
        self.assertEqual(installer.load_config(), original)

    def test_invalid_json_snapshot_does_not_replace_valid_configuration(self):
        original = self.initial_config()
        backup = installer.snapshot()
        (backup / "shell.json").write_text("broken json")
        with self.assertRaises(ValueError):
            installer.restore_data(backup)
        self.assertEqual(installer.load_config(), original)

    def test_uninstall_leaves_another_selected_bar_untouched(self):
        self.initial_config()
        installer.install()
        config = installer.load_config()
        config["bar"]["id"] = "someone.other-bar"
        installer.write_json(self.config / "shell.json", config)
        installer.uninstall()
        self.assertEqual(installer.load_config()["bar"]["id"], "someone.other-bar")

    def test_missing_metrics_dependency_has_an_actionable_message(self):
        with patch.object(os, "geteuid", return_value=1000), patch.object(installer.shutil, "which", side_effect=lambda name: None if name == "btop" else "/usr/bin/" + name):
            with self.assertRaisesRegex(RuntimeError, "sudo pacman.*btop"):
                installer.preflight()

    def test_root_is_rejected_before_any_files_change(self):
        with patch.object(os, "geteuid", return_value=0):
            with self.assertRaisesRegex(RuntimeError, "without sudo"):
                installer.preflight()
        self.assertFalse((self.home / "backups").exists())

    def test_missing_session_has_a_useful_message(self):
        with patch.object(os, "geteuid", return_value=1000), patch.object(installer.shutil, "which", return_value="/usr/bin/tool"), patch.dict(os.environ, {"HYPRLAND_INSTANCE_SIGNATURE": ""}):
            with self.assertRaisesRegex(RuntimeError, "inside your Omarchy"):
                installer.preflight()

    def test_legacy_snapshot_keeps_new_receipt_unchanged(self):
        self.initial_config()
        backup = installer.snapshot()
        metadata = json.loads((backup / "backup.json").read_text())
        metadata["schema"] = 1
        (backup / "backup.json").write_text(json.dumps(metadata))
        self.receipt.parent.mkdir(parents=True, exist_ok=True)
        self.receipt.write_text('{"schema":1,"initialBackup":"existing"}')
        installer.restore_data(backup)
        self.assertTrue(self.receipt.exists())


if __name__ == "__main__":
    unittest.main()
