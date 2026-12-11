# Validation

Unit tests run without a desktop:

```bash
node tests/policy.cjs
node tests/centering.cjs
node tests/resources.cjs
python3 -m unittest discover -s tests -p 'test_*.py'
```

On Omarchy, validate both manifests. Preview `serjin.resources` using `omarchy agent look plugin`. Full-bar previews are not supported by that tool.

Before live QA, use the installer's snapshot. Then verify:

1. Empty workspace: three islands remain visible; monitor `reserved` values stay zero.
2. Open one tiled window: bar hides; no unused strip remains above the window.
3. Move quickly to eight positions along the screen edge, then stop moving for at least five seconds. The bar must stay visible without cycling. Leave the edge: normal hiding resumes.
4. Move into an island, click clock and Wi-Fi, leave the bar while a panel is open, then close it. Native clicks and popup anchoring must work.
5. Expand the tray: its island must cover the expanding widgets, with no clipping or full-width background.
6. Switch to an occupied workspace: only the workspace island appears for two seconds. Click another workspace in that island.
7. Switch to an empty workspace, open a test terminal and close it. The full bar must reappear after the last window closes.
8. Small floating window: full bar visible. Screen-filling floating window or real fullscreen: bar hidden as specified.
9. Manual bar hiding and session locking override temporary reveals.
10. Reveal/hide repeatedly and compare persistent client `at`/`size` before/after. They must not change.
11. Metrics: compare RAM with `/proc/meminfo`, CPU counter deltas with `/proc/stat`, and temperature with the selected hwmon file. Values must refresh, not remain frozen after the initial read.
12. Metrics widths must remain stable; hover details must be readable in pt-BR and English, and clicking must open `btop`.
13. Finish with `hyprctl reload` and `hyprctl configerrors`. Inspect current shell logs for plugin errors.
14. Drag a module between the side and center subregions. The middle island's full bounds must settle around the screen midpoint, even when `centerBegin` and `centerEnd` have different widths. The drop target must stay stable during dragging. Recheck clock and Wi-Fi clicks after the move.

External monitors, vertical bars, rotated screens and future Omarchy versions need their own real-device QA before claiming support.
