# Architecture

`serjin.auto-bar/Bar.qml` inherits the installed native bar through a file URL. It does not fork the native widget/panel implementation. A per-monitor controller classifies windows using Hyprland's native Quickshell data and removes the bar's exclusive zone.

Hidden surfaces are parked outside their screen edge, retaining their native scene graph. A 2-pixel edge surface detects entry. The controller retains a reveal latch across IPC updates. If Qt misses hover while a stationary pointer transfers from the edge surface to the revealed bar, an 800 ms grace timer asks Hyprland's local command socket for `j/cursorpos` before hiding. This fallback stops once hover resumes or the bar hides. It uses no child process. The socket check has a 250 ms timeout.

Window events coalesce for 60 ms. Geometry-only floating-window moves have a 1-second refresh while floating windows exist. Tiled/empty workspaces do not need that geometry poller.

`IslandBackgrounds.qml` replaces only the native full-width fills with three themed rectangles. Their bounds follow the live native module slots and ancestor geometry. The center's three native subregions share one island. Tray contents remain owned and rendered by the native tray. No blur, shadow or offscreen effect is added.

`CenterAlignment.qml` moves the native center box so the centerBegin, center and centerEnd regions share one screen midpoint. It keeps the native box still during dragging, then settles with a theme-aware 180 ms animation. Side islands constrain its available space; native notch placement takes priority. `CenterMath.js` contains the tested placement calculation. No widgets are reordered by this controller.

`WorkspacePeek.qml` embeds the installed native workspace widget in an independent small overlay. It inherits monitor blocks, workspace navigation, scrolling and layout indicators. True fullscreen, manual hiding and session locking suppress this overlay too.

`serjin.resources` is an independent optional bar widget. Its QML singleton owns one procfs/sysfs sampler shared by all widget instances. The parsers are pure JavaScript with unit coverage. The Python sensor discovery only reads recognized CPU hwmon drivers; it does not write sysfs or tune hardware. English and pt-BR text catalogs follow the live shell language.

## Native API dependencies

The plugin expects native `Bar.qml` to expose module slots, popup/drag state, center-box registration, theme colors, its per-screen variants and bar panel geometry. It locates the panel strip's two native fill rectangles. If that structure changes, the three-island decoration may fall back to the native opaque bar and require an update. Future versions are not claimed compatible without testing.

No shell settings, desktop IDs, wallpapers, SSIDs, agent credentials or machine-specific sensor paths are shipped in the repository. The installer edits only the selected bar/background and the optional resources layout entry, with snapshots of affected files.
