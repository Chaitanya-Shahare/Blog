# Vault publisher

Publishes Obsidian notes to this blog and to Substack, hourly, from GitHub Actions.

- A note is published when its front matter has `blog: true` and/or `substack: true`.
- Template and rules: `templates/Blog Post.md` in the vault (cheatsheet at the bottom).
- The vault is pulled with the official Obsidian Headless client (`obsidian-headless`).
- After a run, `blog_url` / `substack_url` / `publish_error` are written back into the note.

Files
- `.github/workflows/publish.yml`: hourly run; manual run defaults to a dry run.
- `publish.py`: converts Obsidian markdown, writes `content/posts/<slug>.md` + `static/images/posts/<slug>/`, posts to Substack.
- `ledger.json`: what has been published. Substack posts are recorded before sending so a post is never emailed twice.
- `sync.sh`: Obsidian Sync pull/push for CI. `setup.sh`: one-time secrets setup, run on your Mac.

Secrets: `OBSIDIAN_AUTH_TOKEN`, `SUBSTACK_COOKIE`, optional `OBSIDIAN_VAULT_PASSWORD`; variable `OBSIDIAN_VAULT`.
When the Substack cookie expires, notes show `publish_error: substack: Substack login failed`; rerun step 3 of `setup.sh` (or `gh secret set SUBSTACK_COOKIE`).
