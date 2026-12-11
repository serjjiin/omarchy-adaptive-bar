#!/usr/bin/env python3
"""Install, check, undo or uninstall the adaptive native Omarchy bar without sudo."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
IDS = ("serjin.auto-bar", "serjin.resources")
HOME = Path.home()
CONFIG = HOME / ".config/omarchy"
STATE = Path(os.environ.get("XDG_STATE_HOME", HOME / ".local/state"))
BACKUPS = STATE / "omarchy-adaptive-bar/backups"
RECEIPT = STATE / "omarchy-adaptive-bar/installation.json"
GLASS = STATE / "omarchy/toggles/hypr/bar-glassy.lua"


def run(*args, capture=False, timeout=30):
    return subprocess.run(args, check=True, text=True, timeout=timeout,
                          stdout=subprocess.PIPE if capture else None).stdout


def load_config():
    path = CONFIG / "shell.json"
    if not path.exists():
        return {}
    data = json.loads(path.read_text())
    if not isinstance(data, dict):
        raise RuntimeError("shell.json must contain a JSON object. No files were changed.")
    return data


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".adaptive-bar.tmp")
    try:
        temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def preflight(metrics=True, native_api=True, configuration=True):
    if os.geteuid() == 0:
        raise RuntimeError("Run as your desktop user, without sudo.")
    required = ("omarchy", "omarchy-shell", "hyprctl") + (("btop", "xdg-terminal-exec") if metrics else ())
    missing = [command for command in required if not shutil.which(command)]
    if missing:
        hint = " Install Omarchy first." if any(name in missing for name in ("omarchy", "omarchy-shell", "hyprctl")) else (
            " Run: sudo pacman -S --needed btop xdg-terminal-exec\n"
            "Or install without metrics: ./install.sh --without-metrics")
        raise RuntimeError("Missing commands: " + ", ".join(missing) + "." + hint)
    if not os.environ.get("HYPRLAND_INSTANCE_SIGNATURE"):
        raise RuntimeError("Open a terminal inside your Omarchy/Hyprland desktop session, then run the installer again.")
    if native_api:
        native = Path(os.environ.get("OMARCHY_PATH", "/usr/share/omarchy"))
        if native != Path("/usr/share/omarchy"):
            raise RuntimeError("This release supports the packaged /usr/share/omarchy installation only.")
        source = native / "shell/plugins/bar/Bar.qml"
        workspaces = native / "shell/plugins/bar/widgets/Workspaces.qml"
        if not source.is_file() or not workspaces.is_file():
            raise RuntimeError("The native Omarchy bar API is missing. Tested version: Omarchy 4.6.1.")
        text = source.read_text()
        if any(api not in text for api in ("function centerBoxFor(", "property var moduleSlots", "property int surfaceThickness")):
            raise RuntimeError("This Omarchy bar has an unsupported API. No files were changed. See docs/TROUBLESHOOTING.md.")
    for plugin in IDS:
        destination = CONFIG / "plugins" / plugin
        if destination.is_symlink() or not destination.parent.resolve().is_relative_to(HOME.resolve()):
            raise RuntimeError(f"Refusing symlink/outside-home plugin destination: {destination}")
    if CONFIG.joinpath("shell.json").is_symlink():
        raise RuntimeError("shell.json is a symlink; use your dotfiles workflow. See docs/TROUBLESHOOTING.md.")
    if configuration:
        load_config()
    run("hyprctl", "monitors", "-j", capture=True, timeout=5)


def targets():
    result = {"shell.json": CONFIG / "shell.json", "bar-glassy.lua": GLASS,
              "installation.json": RECEIPT}
    result.update({plugin: CONFIG / "plugins" / plugin for plugin in IDS})
    return result


def snapshot():
    os.umask(0o077)
    destination = BACKUPS / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    destination.mkdir(parents=True, mode=0o700)
    present = []
    for name, source in targets().items():
        if source.exists():
            present.append(name)
            if source.is_dir():
                shutil.copytree(source, destination / name, symlinks=True)
            else:
                shutil.copy2(source, destination / name)
    write_json(destination / "backup.json", {"schema": 2, "present": present})
    print(f"Backup: {destination}", flush=True)
    return destination


def read_snapshot(backup):
    metadata = json.loads((backup / "backup.json").read_text())
    if metadata.get("schema") not in (1, 2) or not isinstance(metadata.get("present"), list):
        raise RuntimeError("Unknown backup format.")
    for name in metadata["present"]:
        if name not in targets() or not (backup / name).exists():
            raise RuntimeError("Incomplete backup: " + str(name))
    if "shell.json" in metadata["present"]:
        if not isinstance(json.loads((backup / "shell.json").read_text()), dict):
            raise RuntimeError("Invalid shell.json in backup.")
    return metadata


def backup_list():
    if not BACKUPS.is_dir():
        return []
    return sorted(path for path in BACKUPS.iterdir() if path.is_dir() and (path / "backup.json").is_file())


def latest_backup():
    backups = backup_list()
    if not backups:
        raise RuntimeError("No backups found. To switch to the fixed native bar: omarchy bar reset")
    return backups[-1]


def validate_session():
    run("hyprctl", "reload")
    errors = run("hyprctl", "configerrors", capture=True).strip()
    if errors:
        raise RuntimeError("Hyprland reported configuration errors:\n" + errors)


def wait_ready():
    for _ in range(50):
        try:
            if run("omarchy-shell", "shell", "desktopReady", capture=True, timeout=2).strip() == "true":
                return
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            pass
        time.sleep(0.2)
    raise RuntimeError("The Omarchy shell did not become ready. Try: omarchy restart shell")


def restore_data(backup):
    metadata = read_snapshot(backup)
    for name, target in targets().items():
        # Old snapshots did not track the installer receipt.
        if name == "installation.json" and metadata["schema"] == 1:
            continue
        if target.is_symlink() or target.is_file():
            target.unlink()
        elif target.is_dir():
            shutil.rmtree(target)
        if name in metadata["present"]:
            target.parent.mkdir(parents=True, exist_ok=True)
            if (backup / name).is_dir():
                shutil.copytree(backup / name, target, symlinks=True)
            else:
                shutil.copy2(backup / name, target)
    validate_session()
    run("omarchy", "restart", "shell")
    wait_ready()


def has_widget(config, widget):
    return any((entry if isinstance(entry, str) else entry.get("id")) == widget
               for entries in config.get("bar", {}).get("layout", {}).values()
               if isinstance(entries, list) for entry in entries if isinstance(entry, (str, dict)))


def install(metrics=True):
    selected = IDS if metrics else IDS[:1]
    for plugin in selected:
        run("omarchy", "plugin", "validate", str(ROOT / "plugins" / plugin))
    previous = json.loads(RECEIPT.read_text()) if RECEIPT.exists() else {}
    backup = snapshot()
    try:
        for plugin in selected:
            shutil.copytree(ROOT / "plugins" / plugin, CONFIG / "plugins" / plugin, dirs_exist_ok=True)
        run("omarchy", "restart", "shell")
        wait_ready()
        run("omarchy", "bar", "use", "serjin.auto-bar")
        run("omarchy", "bar", "background", "opaque")
        config = load_config()
        # Updating never relocates a module the user has already arranged.
        if metrics and not has_widget(config, "serjin.resources"):
            right = config.get("bar", {}).get("layout", {}).get("right", [])
            has_tray = any((entry if isinstance(entry, str) else entry.get("id")) == "omarchy.tray" for entry in right)
            command = ["omarchy", "bar", "put", "serjin.resources"]
            command += ["--before", "omarchy.tray"] if has_tray else ["--section", "right", "--index", "0"]
            run(*command)
        validate_session()
        write_json(RECEIPT, {"schema": 1, "initialBackup": previous.get("initialBackup", str(backup))})
    except (Exception, KeyboardInterrupt):
        print("Installation interrupted or failed; restoring the snapshot.", file=sys.stderr)
        restore_data(backup)
        raise
    print("Installed. Drag modules to arrange them; the middle island centers automatically.")
    print("Undo this installation: ./install.sh --restore")
    print("Remove the project later: ./install.sh --uninstall")


def uninstall():
    backup = snapshot()
    try:
        config = load_config()
        bar = config.get("bar", {})
        ours = bar.get("id") == IDS[0]
        if ours:
            bar.pop("id", None)
        for section, entries in bar.get("layout", {}).items():
            if isinstance(entries, list):
                bar["layout"][section] = [entry for entry in entries
                    if (entry if isinstance(entry, str) else entry.get("id") if isinstance(entry, dict) else None) != IDS[1]]
        original_background = None
        if ours and RECEIPT.exists():
            initial = Path(json.loads(RECEIPT.read_text())["initialBackup"]) / "shell.json"
            if initial.is_file():
                original_bar = json.loads(initial.read_text()).get("bar", {})
                if original_bar.get("id") != IDS[0]:
                    original_background = original_bar.get("background", "none")
        if CONFIG.joinpath("shell.json").exists():
            write_json(CONFIG / "shell.json", config)
        if original_background in ("none", "opaque", "glassy"):
            run("omarchy", "bar", "background", original_background)
        for plugin in IDS:
            path = CONFIG / "plugins" / plugin
            if path.is_dir():
                shutil.rmtree(path)
        RECEIPT.unlink(missing_ok=True)
        validate_session()
        run("omarchy", "restart", "shell")
        wait_ready()
    except (Exception, KeyboardInterrupt):
        print("Uninstall failed; restoring the snapshot.", file=sys.stderr)
        restore_data(backup)
        raise
    print("Project plugins removed. Your other widgets and their order were preserved.")
    print("Undo this uninstall: ./install.sh --restore")


def main():
    parser = argparse.ArgumentParser(prog="./install.sh", description=__doc__, epilog=(
        "Easy commands: ./install.sh | ./install.sh --check | ./install.sh --restore | "
        "./install.sh --uninstall | ./install.sh --list-backups"))
    parser.add_argument("action", choices=("install", "restore", "check", "uninstall", "backups"))
    parser.add_argument("--without-metrics", action="store_true", help="Install only the adaptive bar; retain any existing metrics")
    parser.add_argument("--backup", type=Path, help="Restore this snapshot instead of the most recent one")
    args = parser.parse_args()
    if args.action == "backups":
        backups = backup_list()
        for path in backups:
            print(path)
        if not backups:
            print("No backups found yet.")
        return
    preflight(metrics=not args.without_metrics and args.action in ("install", "check"),
              native_api=args.action in ("install", "check"), configuration=args.action != "restore")
    if args.action == "check":
        # This action must not reload Hyprland, write files or restart the shell.
        errors = run("hyprctl", "configerrors", capture=True).strip()
        if errors:
            raise RuntimeError("Existing Hyprland errors:\n" + errors)
        print("Ready: native bar API and Hyprland session are available; shell.json is valid.")
        print("Omarchy: " + run("omarchy", "version", capture=True).strip())
        print("No files changed. Install: ./install.sh")
        return
    if args.action == "restore":
        backup = (args.backup or latest_backup()).resolve()
        read_snapshot(backup)
        snapshot()
        restore_data(backup)
        print("Previous bar configuration restored. The replaced state was backed up too.")
        return
    if args.action == "uninstall":
        uninstall()
        return
    install(metrics=not args.without_metrics)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("Interrupted.")
    except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
