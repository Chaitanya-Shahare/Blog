#!/usr/bin/env bash
# One-time setup on your Mac. Run:  bash .publisher/setup.sh
# Stores everything as GitHub secrets on the blog repo, then starts a dry run.
set -euo pipefail
REPO=Chaitanya-Shahare/blog
OB="npx -y obsidian-headless@0.0.14"

echo "== 1/2 Obsidian login (handles 2FA) =="
$OB login
gh secret set OBSIDIAN_AUTH_TOKEN -R "$REPO" < "$HOME/.obsidian-headless/auth_token"

echo
echo "== 2/2 Pick your vault =="
$OB sync-list-remote
read -r -p "Vault name exactly as shown above: " VAULT
gh variable set OBSIDIAN_VAULT -R "$REPO" --body "$VAULT"
read -r -p "Does that vault say end-to-end encryption? [y/N] " E2E
if [[ "$E2E" =~ ^[Yy] ]]; then
  read -r -s -p "Vault encryption password: " PW; echo
  gh secret set OBSIDIAN_VAULT_PASSWORD -R "$REPO" --body "$PW"
fi

echo
gh workflow run publish.yml -R "$REPO" -f dry_run=true
echo "Done. A dry run started (changes nothing). Hourly blog publishing is now live."
echo "For Substack, run: bash .publisher/mac/install.sh"
