#!/bin/bash
# One-time Mac setup for Substack publishing. Run:
#   bash <(curl -fsSL https://raw.githubusercontent.com/Chaitanya-Shahare/Blog/main/.publisher/mac/install.sh)
set -euo pipefail
H="$HOME/.vault-publisher"; LABEL=com.vault-publisher.substack
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
mkdir -p "$H/state/.publisher" "$HOME/Library/Logs"
[ -d "$H/blog" ] || git clone -q https://github.com/Chaitanya-Shahare/Blog.git "$H/blog"
git -C "$H/blog" pull -q --ff-only
[ -d "$H/venv" ] || python3 -m venv "$H/venv"
"$H/venv/bin/pip" -q install --disable-pip-version-check -r "$H/blog/.publisher/requirements.txt"

echo "Substack cookie: Chrome -> substack.com (logged in) -> Cmd+Option+I -> Application"
echo "-> Cookies -> https://substack.com -> 'substack.sid' -> copy Value"
read -r -s -p "Paste substack.sid value: " SID; echo
security add-generic-password -U -s vault-publisher-substack -a substack -T /usr/bin/security -w "substack.sid=${SID#substack.sid=}"

cat > "$PLIST" <<P
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array><string>/bin/bash</string><string>$H/blog/.publisher/mac/run.sh</string></array>
  <key>StartInterval</key><integer>3600</integer>
  <key>RunAtLoad</key><false/>
  <key>StandardOutPath</key><string>$HOME/Library/Logs/vault-publisher.log</string>
  <key>StandardErrorPath</key><string>$HOME/Library/Logs/vault-publisher.log</string>
</dict></plist>
P
launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"

echo; echo "Dry run (changes nothing):"
DRY_RUN=1 bash "$H/blog/.publisher/mac/run.sh"
echo; echo "Installed. Substack publishing runs hourly while the Mac is awake."
echo "Log: ~/Library/Logs/vault-publisher.log"
