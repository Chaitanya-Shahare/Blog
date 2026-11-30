#!/usr/bin/env bash
# Obsidian Sync for CI.  sync.sh pull  -> download the vault (never uploads)
#                        sync.sh push  -> upload our front matter edits
set -euo pipefail
V="$VAULT_DIR"
mkdir -p "$V"

if ! ob sync-status --path "$V" >/dev/null 2>&1; then
  args=(--vault "$OBSIDIAN_VAULT" --path "$V" --device-name github-publisher --json)
  if [ -n "${OBSIDIAN_VAULT_PASSWORD:-}" ]; then args+=(--password "$OBSIDIAN_VAULT_PASSWORD"); fi
  ob sync-setup "${args[@]}"
  # notes + images only; never touch app/plugin settings
  ob sync-config --path "$V" --configs "" --file-types image --mode pull-only
fi

case "${1:-}" in
  pull)
    ob sync-config --path "$V" --mode pull-only >/dev/null
    ob sync --path "$V"
    ;;
  push)
    ob sync-config --path "$V" --mode bidirectional >/dev/null
    ob sync --path "$V"
    ob sync-config --path "$V" --mode pull-only >/dev/null
    ;;
  *) echo "usage: sync.sh pull|push" >&2; exit 2 ;;
esac
