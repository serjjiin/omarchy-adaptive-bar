#!/usr/bin/env python3
"""Install or restore the two user plugins; never write packaged Omarchy files."""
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
GLASS = STATE / "omarchy/toggles/hypr/bar-glassy.lua"


def run(*args, capture=False):
    return subprocess.run(args, check=True, text=True, stdout=subprocess.PIPE if capture else None).stdout


def preflight(metrics=True):
    if os.geteuid() == 0:
        raise RuntimeError("Run as your desktop user, without sudo.")
    for command in ("omarchy", "omarchy-shell", "hyprctl") + (("btop", "xdg-terminal-exec") if metrics else ()):
        if not shutil.which(command):
            raise RuntimeError(f"Required command not found: {command}")
    native = Path(os.environ.get("OMARCHY_PATH", "/usr/share/omarchy"))
    if native != Path("/usr/share/omarchy"):
        raise RuntimeError("This release supports the packaged /usr/share/omarchy installation only.")
    for relative in ("shell/plugins/bar/Bar.qml", "shell/plugins/bar/widgets/Workspaces.qml"):
        if not (native / relative).is_file():
            raise RuntimeError("Required native bar API is missing; see the compatibility notes.")
    for plugin in IDS:
        destination = CONFIG / "plugins" / plugin
        if destination.is_symlink() or not destination.parent.resolve().is_relative_to(HOME.resolve()):
            raise RuntimeError(f"Refusing unsafe plugin destination: {destination}")
    if CONFIG.joinpath("shell.json").is_symlink():
        raise RuntimeError("shell.json is a symlink; back up and configure the plugins manually.")
    run("hyprctl", "monitors", "-j", capture=True)


def snapshot():
    os.umask(0o077)
    destination = BACKUPS / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    destination.mkdir(parents=True, mode=0o700)
    present = []
    candidates = {"shell.json": CONFIG / "shell.json", "bar-glassy.lua": GLASS}
    candidates.update({plugin: CONFIG / "plugins" / plugin for plugin in IDS})
    for name, source in candidates.items():
        if source.exists():
            present.append(name)
            if source.is_dir():
                shutil.copytree(source, destination / name, symlinks=True)
            else:
                shutil.copy2(source, destination / name)
    (destination / "backup.json").write_text(json.dumps({"schema": 1, "present": present}, indent=2) + "\n")
    print(f"Backup: {destination}", flush=True)
    return destination


def validate_session():
    run("hyprctl", "reload")
    errors = run("hyprctl", "configerrors", capture=True).strip()
    if errors:
        raise RuntimeError("Hyprland reported configuration errors:\n" + errors)


def wait_ready():
    for _ in range(50):
        try:
            if run("omarchy-shell", "shell", "desktopReady", capture=True).strip() == "true":
                return
        except subprocess.CalledProcessError:
            pass
        time.sleep(0.2)
    raise RuntimeError("The Omarchy shell did not become ready in 10 seconds.")


def restore_data(backup):
    metadata = json.loads((backup / "backup.json").read_text())
    if metadata.get("schema") != 1:
        raise RuntimeError("Unknown backup format.")
    targets = {"shell.json": CONFIG / "shell.json", "bar-glassy.lua": GLASS}
    targets.update({plugin: CONFIG / "plugins" / plugin for plugin in IDS})
    for name in metadata["present"]:
        if name not in targets or not (backup / name).exists():
            raise RuntimeError("Incomplete backup: " + name)
    for name, target in targets.items():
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "restore", "check"))
    parser.add_argument("--without-metrics", action="store_true", help="Install only the adaptive native bar")
    parser.add_argument("--backup", type=Path, help="Snapshot directory for restore")
    args = parser.parse_args()
    preflight(metrics=not args.without_metrics and args.action == "install")
    if args.action == "check":
        validate_session()
        print(run("omarchy-shell", "serjin.auto-bar", "diagnostics", capture=True))
        return
    if args.action == "restore":
        if not args.backup:
            parser.error("restore requires --backup PATH")
        # Verify the requested snapshot before changing or backing up anything.
        json.loads((args.backup / "backup.json").read_text())
        snapshot()
        restore_data(args.backup.resolve())
        print("Previous bar configuration restored.")
        return
    selected = IDS[:1] if args.without_metrics else IDS
    for plugin in selected:
        run("omarchy", "plugin", "validate", str(ROOT / "plugins" / plugin))
    backup = snapshot()
    try:
        for plugin in selected:
            shutil.copytree(ROOT / "plugins" / plugin, CONFIG / "plugins" / plugin, dirs_exist_ok=True)
        # Register new widget manifests before asking the CLI to place them.
        run("omarchy", "restart", "shell")
        wait_ready()
        run("omarchy", "bar", "use", "serjin.auto-bar")
        run("omarchy", "bar", "background", "opaque")
        if not args.without_metrics:
            config = json.loads((CONFIG / "shell.json").read_text())
            right = config.get("bar", {}).get("layout", {}).get("right", [])
            has_tray = any((entry if isinstance(entry, str) else entry.get("id")) == "omarchy.tray" for entry in right)
            command = ["omarchy", "bar", "put", "serjin.resources"]
            command += ["--before", "omarchy.tray"] if has_tray else ["--section", "right", "--index", "0"]
            run(*command)
        validate_session()
    except Exception:
        print("Installation failed; restoring the snapshot.", file=sys.stderr)
        restore_data(backup)
        raise
    print("Installed. Keep the printed backup path to restore this exact state.")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
