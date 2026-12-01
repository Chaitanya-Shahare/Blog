#!/bin/bash
# Hourly Substack publisher on the Mac (launchd: com.vault-publisher.substack).
# Substack's Cloudflare blocks GitHub's servers, so this part runs from home internet.
set -euo pipefail
HOME_DIR="$HOME/.vault-publisher"
export VAULT_DIR="${VAULT_DIR:-$HOME/Documents/personal-wiki}"
export PUBLISH_TARGETS=substack NO_GIT=1
export SUBSTACK_COOKIE="$(security find-generic-password -s vault-publisher-substack -w)"
echo "== $(date '+%F %T')"
git -C "$HOME_DIR/blog" pull -q --ff-only || echo "code update skipped"
cd "$HOME_DIR/state"   # ledger lives here: .publisher/ledger.json
exec "$HOME_DIR/venv/bin/python" "$HOME_DIR/blog/.publisher/publish.py"
