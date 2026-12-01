# Vault publisher

Publishes Obsidian notes to this blog (hourly, GitHub Actions) and to Substack (hourly, from the Mac:
Substack's Cloudflare blocks GitHub's servers). Mac setup: `bash .publisher/mac/install.sh`.

- A note is published when its front matter has `blog: true` and/or `substack: true`.
- Template and rules: `templates/Blog Post.md` in the vault (cheatsheet at the bottom).
- The vault is pulled with the official Obsidian Headless client (`obsidian-headless`).
- After a run, `blog_url` / `substack_url`, or `blog_error` / `substack_error` are written back into the note.

Files
- `.github/workflows/publish.yml`: hourly run; manual run defaults to a dry run.
- `publish.py`: converts Obsidian markdown, writes `content/posts/<slug>.md` + `static/images/posts/<slug>/`, posts to Substack.
- `ledger.json`: what has been published. Substack posts are recorded before sending so a post is never emailed twice.
- `sync.sh`: Obsidian Sync pull/push for CI. `setup.sh`: one-time secrets setup, run on your Mac.

Secrets: `OBSIDIAN_AUTH_TOKEN`, `SUBSTACK_COOKIE`, optional `OBSIDIAN_VAULT_PASSWORD`; variable `OBSIDIAN_VAULT`.
When the Substack cookie expires, notes show `substack_error: Substack login failed`; rerun `.publisher/mac/install.sh`.
Mac log: `~/Library/Logs/vault-publisher.log`. Mac ledger: `~/.vault-publisher/state/.publisher/ledger.json`.
