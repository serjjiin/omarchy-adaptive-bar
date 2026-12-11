# Installation and recovery

Run `./install.sh --check` from a terminal inside your Omarchy desktop session. It does not modify configuration or reload Hyprland. The default check includes the optional metrics dependencies; use `./install.sh --check --without-metrics` to check only the bar.

## Missing commands

Omarchy usually includes the required tools. If the installer reports missing `btop` or `xdg-terminal-exec`, run this yourself:

```bash
sudo pacman -S --needed btop xdg-terminal-exec
```

Or install only the bar with `./install.sh --without-metrics`. This option does not remove a metrics widget you already installed.

If `git` or `python3` is unavailable, before cloning/installing:

```bash
sudo pacman -S --needed git python
```

If Omarchy or Hyprland itself is missing, this plugin is not a standalone desktop. Install it on a supported Omarchy system.

## No graphical session or sudo error

Use the normal desktop user, not root. Open a terminal from Omarchy and run `./install.sh` there. Do not run it from a root shell, boot console or unrelated SSH session. The installer never needs sudo.

## Directory already exists / executable bit missing

If you already cloned the project, enter that directory, run `git pull --ff-only`, then `./install.sh`. Do not clone a second copy over it.

For a ZIP download that lost the executable bit, use `bash install.sh` instead of `./install.sh`.

## Unsupported Omarchy version

The project is tested on Omarchy 4.6.1 and checks for the native QML APIs it uses. Future versions can still need adaptation even if those checks pass. If required APIs are missing, installation stops before changing files. Do not edit `/usr/share/omarchy` to bypass the check; report your Omarchy version and the error in an issue.

Uninstall and restore do not require the adaptive bar's native API checks to pass, so an upstream API change does not by itself block recovery. Restore can also replace a broken live `shell.json` with a valid snapshot; it validates the selected snapshot before touching the current files.

## Dotfiles symlinks

The automated installer refuses a symlinked `shell.json` or plugin destination. It cannot know whether a link points at your editable dotfiles or packaged system files. Keep using your dotfiles manager rather than replacing or unlinking those paths blindly. The required project files are under `plugins/`; the native CLI selects the bar with `omarchy bar use serjin.auto-bar` and places the widget with `omarchy bar put serjin.resources --section right --index 0` after you manage the files yourself.

## Update conflicts

If you edited the plugin source locally, `git pull --ff-only` may stop to protect your work. Run `git status` and review your edits. Commit them on your own branch or deliberately save them before updating. Do not run `git reset --hard` just to follow the quick-start guide.

## Recover

Undo the last installation, restoration or uninstall:

```bash
./install.sh --restore
```

Each undo also saves the state it replaces. Repeating undo can therefore switch between the two most recent states.

Choose an older backup:

```bash
./install.sh --list-backups
./install.sh --restore --backup /exact/path/from/the/list
```

Remove just this project, keeping unrelated widget edits:

```bash
./install.sh --uninstall
```

Quickly switch to the fixed native bar while keeping all widgets:

```bash
omarchy bar reset
```

If the shell is not responding, run `omarchy restart shell`, then try recovery again. Existing unrelated Hyprland errors appear through `hyprctl configerrors` and should be fixed separately. Backup directories are private to your user and remain available after uninstall.
