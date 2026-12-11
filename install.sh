#!/usr/bin/env bash
set -euo pipefail
task_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
if ! command -v python3 >/dev/null 2>&1; then
  echo 'Python is required. Run: sudo pacman -S --needed python' >&2
  exit 1
fi
action=install
case "${1:-}" in
  install|check|restore|uninstall|backups) action="$1"; shift ;;
  --check) action=check; shift ;;
  --restore) action=restore; shift ;;
  --uninstall) action=uninstall; shift ;;
  --list-backups) action=backups; shift ;;
  --help|-h) exec python3 "$task_root/scripts/manage.py" --help ;;
esac
exec python3 "$task_root/scripts/manage.py" "$action" "$@"
