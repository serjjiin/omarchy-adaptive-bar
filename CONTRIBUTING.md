# Contributing

Open an issue describing your Omarchy and Quickshell versions, bar position, monitor scale, expected behavior and minimal reproduction. Include only relevant diagnostics; remove private desktop titles, SSIDs and agent/account data from screenshots or logs.

Run the unit tests and plugin validation before a pull request. For UI changes, follow the manual QA checklist and include a cropped, privacy-safe comparison. Keep native Omarchy widgets and panel behavior intact, preserve backup/restore, and avoid periodic subprocesses or network calls for local system metrics.

Changes to the native bar belong upstream in Omarchy. Do not ask users to patch `/usr/share/omarchy` to install this project.
