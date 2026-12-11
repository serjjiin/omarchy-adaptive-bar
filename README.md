# Omarchy Adaptive Bar

Three compact islands, contextual auto-hide, a workspace peek and optional system metrics for the **native Omarchy bar**. Built for a small laptop display without replacing Omarchy's Wi-Fi, audio, power, agent or calendar panels.

**[Documentação em português](docs/LEIA-ME.md)** · [Architecture and compatibility](docs/ARCHITECTURE.md)

## Behavior

| Desktop state | What appears |
|---|---|
| Empty workspace | All three islands stay visible |
| Small floating windows | All three islands stay visible |
| Tiled or screen-filling window | Bar hides; the screen edge reveals it |
| Workspace change on an occupied desktop | Only the workspace island appears for 2 seconds |
| Pointer on the bar or a panel open | Bar stays available |
| Pointer leaves | Bar hides after an 800 ms grace period |
| Real fullscreen, lock or manual bar hiding | Automatic reveals are suppressed |

The bar **never reserves screen space**. Revealing it does not resize windows. Islands have solid theme backgrounds and rounded corners; gaps remain transparent. The native menu, widget order, gestures, tooltips and panels stay in place.

The entire middle island centers as one group, including widgets dropped before or after the clock. After a native drag ends, it settles with a short 180 ms animation. Centering pauses during dragging and respects the desktop's disabled-animation setting. Side islands retain their native edge alignment.

The optional resources widget shows **RAM used, CPU usage and CPU temperature**, with stable widths, details on hover and a click-through to `btop`.

![Compact resources widget](assets/resources.png)

## Compatibility

- Tested with **Omarchy 4.6.1**, its packaged Quickshell shell and Hyprland's Lua configuration.
- Requires the stock `/usr/share/omarchy` installation, `python3` and, for the metrics shortcut, `btop` and `xdg-terminal-exec`.
- The bar inherits native QML and uses internal surface/slot APIs. Future Omarchy updates can require adapting this plugin. This is an independent project, not an official Omarchy component.
- The 1920×1080 internal display at scale 1.25 has been tested interactively. External-monitor coordinates have unit coverage; physical HDMI and rotated/vertical bars have not been certified.

## Install

Run from your desktop session, **without sudo**. Read the installer before running it.

```bash
git clone https://github.com/serjjiin/omarchy-adaptive-bar.git
cd omarchy-adaptive-bar
./install.sh
```

Only the two project plugins, the selected bar and the resources layout entry are installed. The rest of your widgets and personal configuration are retained. The native glassy-bar toggle is disabled because islands use opaque fills. A timestamped snapshot of affected files is printed before any change. The installer reloads Hyprland and checks `configerrors`; installation failures trigger restoration.

To omit metrics:

```bash
./install.sh --without-metrics
```

This does not uninstall an already installed metrics widget. You can also place it manually with Omarchy's bar editor.

## Restore or disable

Return to the original fixed native bar, preserving your widgets:

```bash
omarchy bar reset
```

Restore the exact affected files saved by an installation (also snapshots the current state first):

```bash
python3 scripts/manage.py restore --backup /path/printed/by/the/installer
```

Snapshots live under `${XDG_STATE_HOME:-$HOME/.local/state}/omarchy-adaptive-bar/backups`. Full restoration also restores the saved widget layout, so changes made after that snapshot are replaced.

## Metrics UX and sampling

- Memory is `MemTotal − MemAvailable`, rather than counting reclaimable Linux caches as unavailable memory. `G` on the compact label means GiB; the tooltip shows the full unit and available memory.
- CPU usage is the busy fraction of `/proc/stat` counter deltas. Guest counters are not counted twice. The first value appears after an initial 1-second sample, then updates every 5 seconds.
- CPU temperature prefers a recognized CPU hwmon driver and package/control sensor. GPU, SSD and battery sensors are excluded. Unsupported hardware shows `—` instead of an unrelated temperature.
- Three consecutive readings at least 90% RAM use or at least 85 °C highlight that indicator. CPU activity alone stays neutral. These are UI thresholds, not firmware limits or thermal controls.
- A shared QML singleton reads procfs/sysfs every 5 seconds, including while the bar is hidden. Sensor discovery launches Python once per plugin load. No periodic sampling subprocesses, network requests or telemetry are used.
- Tooltips follow Omarchy's language, with English and Brazilian Portuguese catalogs. Other languages fall back to English. Vertical layout uses icons with details on hover.

## Development

```bash
node tests/policy.cjs
node tests/centering.cjs
node tests/resources.cjs
python3 -m unittest discover -s tests -p 'test_*.py'
omarchy plugin validate plugins/serjin.auto-bar
omarchy plugin validate plugins/serjin.resources
omarchy agent look plugin plugins/serjin.resources
```

The preview command supports bar **widgets**; the full bar is verified in a running desktop session. Use an installation snapshot before live testing. [Manual QA cases](docs/TESTING.md) cover native menus, workspace peeks, stationary-pointer handoff and geometry stability.

## Credits and license

[Omarchy](https://github.com/omacom/omarchy) supplies the native bar, widgets, theme system and panels. They remain installed and owned by Omarchy; this repository does not ship a copied native shell. Nerd Font icons are provided by the desktop's installed font. Project code is licensed under [MIT](LICENSE).
