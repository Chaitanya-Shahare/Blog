#!/usr/bin/env bash
# Obsidian Sync for CI.  sync.sh pull  -> download the vault (never uploads)
#                        sync.sh push  -> upload our front matter edits
set -euo pipefail
# All ob output goes to a private file: it lists every note path, and logs here are public.
quiet(){ "$@" >/tmp/ob.log 2>&1 || { echo "ob failed: $1 $2 (details hidden to keep note names private)" >&2; exit 1; }; }
V="$VAULT_DIR"
mkdir -p "$V"

if ! ob sync-status --path "$V" >/dev/null 2>&1; then
  args=(--vault "$OBSIDIAN_VAULT" --path "$V" --device-name github-publisher --json)
  if [ -n "${OBSIDIAN_VAULT_PASSWORD:-}" ]; then args+=(--password "$OBSIDIAN_VAULT_PASSWORD"); fi
  quiet ob sync-setup "${args[@]}"
  # notes + images only; never touch app/plugin settings
  quiet ob sync-config --path "$V" --configs "" --file-types image --mode pull-only
fi

case "${1:-}" in
  pull)
    quiet ob sync-config --path "$V" --mode pull-only
    quiet ob sync --path "$V"
    ;;
  push)
    quiet ob sync-config --path "$V" --mode bidirectional
    quiet ob sync --path "$V"
    quiet ob sync-config --path "$V" --mode pull-only
    ;;
  *) echo "usage: sync.sh pull|push" >&2; exit 2 ;;
esac
