#!/usr/bin/env python3
"""Publish Obsidian notes to the Hugo blog and Substack.

A note is picked up when its front matter has `blog: true` and/or `substack: true`.
Runs inside the blog repo (cwd). Env:
  VAULT_DIR          path to the synced vault (required)
  DRY_RUN=1          report only, change nothing
  SUBSTACK_COOKIE    "substack.sid=..." (or just the value)
  SUBSTACK_URL       publication URL, default https://chaitanyashahare.substack.com
  BLOG_URL           default https://blog.chaitanyashahare.com/
  CHANGED_NOTES      file to write the list of notes we edited (for the sync-up step)
  GITHUB_OUTPUT      set by Actions; we write blog_changed=true|false

Safety: Substack posts email subscribers, so a post is recorded in the ledger
(and pushed) as "publishing" BEFORE the publish call. A note that has a ledger
entry or a substack_url is never sent again.
"""
import base64
import datetime as dt
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import unicodedata
import urllib.parse
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml
from markdown_it import MarkdownIt
from PIL import Image

VAULT = Path(os.environ["VAULT_DIR"]).resolve()
BLOG = Path.cwd()
DRY = os.environ.get("DRY_RUN") in ("1", "true")
LEDGER_PATH = BLOG / ".publisher" / "ledger.json"
HEARTBEAT = BLOG / ".publisher" / "heartbeat"
IST = ZoneInfo("Asia/Kolkata")
BLOG_URL = os.environ.get("BLOG_URL", "https://blog.chaitanyashahare.com/").rstrip("/") + "/"
SUBSTACK_URL = os.environ.get("SUBSTACK_URL", "https://chaitanyashahare.substack.com").rstrip("/")
SKIP_TOP = {"templates"}
IMG_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}
MAX_W = 1600
# GitHub runs "blog" (Substack blocks GitHub IPs); the Mac runs "substack".
TARGETS = {t.strip() for t in os.environ.get("PUBLISH_TARGETS", "blog,substack").split(",") if t.strip()}
ERR_KEY = "publish_error" if len(TARGETS) != 1 else f"{next(iter(TARGETS))}_error"

FM_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.S)


def log(*a):
    print(*a, flush=True)


# ---------------------------------------------------------------- helpers

def truthy(v):
    return v is True or str(v).strip().lower() in ("true", "yes", "1")


def slugify(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s[:80].strip("-") or "post"


def today_ist():
    return dt.datetime.now(IST).date()


def as_date(v):
    if v is None or v == "":
        return None
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    try:
        return dt.date.fromisoformat(str(v).strip()[:10])
    except ValueError:
        return None


def git(*args, check=True):
    return subprocess.run(["git", *args], cwd=BLOG, check=check, text=True, capture_output=True)


def commit_push(msg):
    if DRY or os.environ.get("NO_GIT") == "1":
        return
    git("add", "-A", "content", "static", ".publisher")
    if git("diff", "--cached", "--quiet", check=False).returncode == 0:
        return
    git("commit", "-m", msg)
    for _ in range(3):
        if git("push", check=False).returncode == 0:
            return
        git("pull", "--rebase", check=False)
    raise RuntimeError("git push to blog repo failed")


# ---------------------------------------------------------------- vault

class Vault:
    def __init__(self, root):
        self.root = root
        self.by_name = {}
        for p in root.rglob("*"):
            if p.suffix.lower() in IMG_EXT and ".trash" not in p.parts and ".git" not in p.parts and p.is_file():
                self.by_name.setdefault(p.name.lower(), p)

    def notes(self):
        for p in sorted(self.root.rglob("*.md")):
            rel = p.relative_to(self.root)
            if any(part.startswith(".") for part in rel.parts) or rel.parts[0] in SKIP_TOP:
                continue
            yield p

    def resolve(self, ref, note_dir):
        """Find an image the way Obsidian does: exact path, relative, then by file name."""
        ref = urllib.parse.unquote(ref.strip().strip("<>"))
        ref = re.sub(r"^!?\[\[|\]\]$", "", ref).split("|")[0].split("#")[0].strip()
        if re.match(r"^https?://", ref):
            return ref
        for cand in (self.root / ref, note_dir / ref):
            if cand.is_file():
                return cand
        hit = self.by_name.get(Path(ref).name.lower())
        if hit:
            return hit
        raise ValueError(f"image not found: {ref}")


def parse_note(path):
    text = path.read_text(encoding="utf-8")
    m = FM_RE.match(text)
    if not m or not re.search(r"^(blog|substack)\s*:", m.group(1), re.M):
        return None
    try:
        fm = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        return None
    if not isinstance(fm, dict):
        return None
    return fm, text[m.end():]


def set_fm(path, updates):
    """Set/remove single-line front matter keys without touching anything else."""
    text = path.read_text(encoding="utf-8")
    m = FM_RE.match(text)
    lines = m.group(1).split("\n")
    out = list(lines)
    for k, v in updates.items():
        out = [l for l in out if not re.match(rf"^{re.escape(k)}\s*:", l)]
        if v is not None:
            out.append(f"{k}: {json.dumps(v, ensure_ascii=False)}")
    if out == lines:
        return False
    if not DRY:
        path.write_text("---\n" + "\n".join(out) + "\n---\n" + text[m.end():], encoding="utf-8")
    return True


# ---------------------------------------------------------------- obsidian -> neutral markdown

DIM_RE = re.compile(r"^\s*\d+(x\d+)?\s*$")


def normalize(body, note_path, vault):
    """Return (markdown, images). Images become ![caption](img://N)."""
    images = []

    def add_img(target, caption):
        caption = "" if (caption is None or DIM_RE.match(caption)) else caption.strip()
        images.append({"src": vault.resolve(target, note_path.parent), "caption": caption})
        return f"![{caption}](img://{len(images) - 1})"

    body = re.sub(r"%%.*?%%", "", body, flags=re.S)
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)

    # drop the leading H1 (it is the title)
    m = re.match(r"\s*#\s+(.+?)\s*(\n|$)", body)
    title_h1 = None
    if m:
        title_h1 = m.group(1).strip()
        body = body[m.end():]

    # one pass, so image numbers follow document order (img://0 is the first image)
    def image(m):
        if m.group("wt") is not None:
            target, alias = m.group("wt"), m.group("wa")
            if Path(target.split("#")[0]).suffix.lower() in IMG_EXT:
                return add_img(target, alias)
            return ""  # note / pdf embeds are dropped
        return add_img(m.group("u1") or m.group("u2"), m.group("alt"))

    body = re.sub(
        r"!\[\[(?P<wt>[^\]|]+?)(?:\|(?P<wa>[^\]]*))?\]\]"
        r'|!\[(?P<alt>[^\]]*)\]\((?:<(?P<u1>[^>]+)>|(?P<u2>[^)\s]+))(?:\s+"[^"]*")?\)',
        image, body)

    def wikilink(m):
        target, alias = m.group(1), m.group(2)
        if alias:
            return alias
        name, _, heading = target.partition("#")
        return name or heading

    body = re.sub(r"\[\[([^\]|]+?)(?:\|([^\]]+))?\]\]", wikilink, body)

    # callouts -> plain blockquotes with a bold title
    def callout(m):
        kind, title = m.group(1), m.group(2).strip()
        return f"> **{title or kind.capitalize()}**"

    body = re.sub(r"^>\s*\[!(\w+)\][+-]?[ \t]*(.*)$", callout, body, flags=re.M)
    return body.strip() + "\n", images, title_h1


# ---------------------------------------------------------------- images

def load_image(src):
    """Return (bytes, ext, width, height), downscaled to MAX_W."""
    if isinstance(src, str):
        raise ValueError("remote image")
    raw = src.read_bytes()
    ext = src.suffix.lower()
    if ext in (".svg", ".gif"):
        return raw, ext, None, None
    im = Image.open(io.BytesIO(raw))
    w, h = im.size
    if w <= MAX_W:
        return raw, ext, w, h
    im = im.resize((MAX_W, round(h * MAX_W / w)), Image.LANCZOS)
    buf = io.BytesIO()
    fmt = "PNG" if ext == ".png" else "WEBP" if ext == ".webp" else "JPEG"
    if fmt == "JPEG" and im.mode not in ("RGB", "L"):
        im = im.convert("RGB")
    im.save(buf, fmt, quality=85, optimize=True)
    return buf.getvalue(), ext, im.size[0], im.size[1]


MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif",
        ".webp": "image/webp", ".svg": "image/svg+xml"}


# ---------------------------------------------------------------- blog

def yaml_str(s):
    return json.dumps(s, ensure_ascii=False)


GEN_MARK = "# generated by vault-publisher"


def build_blog(post, entry):
    slug = post["slug"]
    dest = BLOG / "content" / "posts" / f"{slug}.md"
    if (BLOG / "content" / "posts" / slug).is_dir() or (
            dest.exists() and GEN_MARK not in dest.read_text(encoding="utf-8")):
        raise RuntimeError(f"the blog already has a post at /posts/{slug}/ that wasn't made from the vault. "
                           f"Add  slug: some-other-slug  to the note to publish it separately")
    img_dir = BLOG / "static" / "images" / "posts" / slug
    url_of = {}
    wanted = set()

    def blog_img(i):
        if i in url_of:
            return url_of[i]
        src = post["images"][i]["src"] if isinstance(i, int) else i
        if isinstance(src, str):
            url_of[i] = src
            return src
        data, ext, _, _ = load_image(src)
        name = f"{slugify(src.stem)[:40]}-{hashlib.sha1(data).hexdigest()[:8]}{ext}"
        wanted.add(name)
        dest = img_dir / name
        if not dest.exists() and not DRY:
            img_dir.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        url_of[i] = f"/images/posts/{slug}/{name}"
        return url_of[i]

    body = post["md"]
    if post["header_from_body"] is not None:
        body = re.sub(rf"!\[[^\]]*\]\(img://{post['header_from_body']}\)[ \t]*\n?", "", body, count=1)

    def figure(m):
        cap, i = m.group(1), int(m.group(2))
        src = blog_img(i)
        if cap:
            c = cap.replace('"', "&quot;")
            return f'{{{{< figure src="{src}" alt="{c}" caption="{c}" >}}}}'
        return f"![]({src})"

    body = re.sub(r"!\[([^\]]*)\]\(img://(\d+)\)", figure, body)
    body = re.sub(r"==(.+?)==", r"<mark>\1</mark>", body)

    header = blog_img(post["header"]) if post["header"] is not None else ""
    og = blog_img(post["og"]) if post["og"] is not None else header

    entry.setdefault("blog_date", dt.datetime.now(IST).replace(microsecond=0).isoformat())
    tags = [t for t in post["tags"] if t.lower() not in ("blog", "substack")]
    fm = [
        "---",
        f"title: {yaml_str(post['title'])}",
        f"slug: {yaml_str(slug)}",
        f"date: {entry['blog_date']}",
        f"description: {yaml_str(post['description'])}",
        "draft: false",
        'subtitle: ""',
        f"header_img: {yaml_str(header)}",
        "images:" + (f"\n- {yaml_str(og)}" if og else " []"),
        "toc: false",
        f"tags: {json.dumps(tags, ensure_ascii=False)}",
        "categories: []",
        "series: []",
        "comment: true",
        GEN_MARK,
        "---",
        "",
    ]
    content = "\n".join(fm) + body
    changed = not dest.exists() or dest.read_text(encoding="utf-8") != content
    if changed and not DRY:
        dest.write_text(content, encoding="utf-8")
    if img_dir.exists() and not DRY:
        for f in img_dir.iterdir():
            if f.name not in wanted:
                f.unlink()
                changed = True
    return BLOG_URL + "posts/" + slug + "/", changed


# ---------------------------------------------------------------- substack

class Substack:
    def __init__(self):
        from substack import Api
        cookie = os.environ.get("SUBSTACK_COOKIE", "").strip()
        if not cookie:
            raise RuntimeError("SUBSTACK_COOKIE secret is not set")
        if "=" not in cookie:
            cookie = "substack.sid=" + cookie
        try:
            self.api = Api(cookies_string=cookie, publication_url=SUBSTACK_URL)
            self.user_id = self.api.get_user_id()
        except Exception as e:
            raise RuntimeError(f"Substack login failed: cookie expired or request blocked ({str(e)[:120]})")

    def upload(self, src):
        if isinstance(src, str):
            payload = src
        else:
            data, ext, w, h = load_image(src)
            payload = f"data:{MIME[ext]};base64," + base64.b64encode(data).decode()
        r = self.api._session.post(f"{self.api.publication_url}/image", data={"image": payload})
        r.raise_for_status()
        return r.json()["url"]

    def publish(self, post, entry, save_ledger):
        cache = {}

        def img(i):
            if i not in cache:
                src = post["images"][i]["src"] if isinstance(i, int) else i
                cache[i] = (self.upload(src), src)
            return cache[i]

        def image_node(i, caption):
            url, src = img(i)
            w = h = None
            if not isinstance(src, str):
                _, _, w, h = load_image(src)
            node = {"type": "captionedImage", "content": [{"type": "image2", "attrs": {
                "src": url, "fullscreen": False, "imageSize": "normal", "height": h, "width": w,
                "resizeWidth": 728, "bytes": None, "alt": caption or None, "title": None,
                "type": None, "href": None, "belowTheFold": False, "internalRedirect": None}}]}
            if caption:
                node["content"].append({"type": "caption", "content": [{"type": "text", "text": caption}]})
            return node

        md = re.sub(r"==(.+?)==", r"\1", post["md"])
        doc = md_to_prosemirror(md, image_node)
        cover = None
        if post["og"] is not None or post["header"] is not None:
            cover = img(post["og"] if post["og"] is not None else post["header"])[0]

        draft = self.api.post_draft({
            "draft_title": post["title"], "draft_subtitle": post["description"],
            "draft_body": json.dumps(doc), "draft_bylines": [{"id": int(self.user_id), "is_guest": False}],
            "audience": "everyone", "draft_section_id": None, "section_chosen": True,
            "write_comment_permissions": "everyone",
        })
        did = draft["id"]
        if cover:
            self.api.put_draft(did, cover_image=cover)
        # record intent before the irreversible step
        entry["substack"] = {"state": "publishing", "draft_id": did}
        save_ledger(f"substack: publishing {post['slug']}")
        self.api.prepublish_draft(did)
        res = self.api.publish_draft(did, send=True, share_automatically=False)
        url = res.get("canonical_url") or f"{SUBSTACK_URL}/p/{res.get('slug') or did}"
        entry["substack"] = {"state": "published", "draft_id": did, "url": url}
        save_ledger(f"substack: published {post['slug']}")
        return url


def md_to_prosemirror(md, image_node):
    """Markdown -> Substack's ProseMirror JSON."""
    parser = MarkdownIt("commonmark").enable("strikethrough").enable("table")
    tokens = parser.parse(md)
    src_lines = md.split("\n")
    root = {"type": "doc", "content": []}
    stack = [root]

    def append(node):
        stack[-1].setdefault("content", []).append(node)

    def push(node):
        append(node)
        stack.append(node)

    i = 0
    while i < len(tokens):
        t = tokens[i]
        ty = t.type
        if ty == "paragraph_open":
            kids = tokens[i + 1].children or []
            imgs = [c for c in kids if c.type == "image" and (c.attrGet("src") or "").startswith("img://")]
            rest = [c for c in kids if c.type not in ("image", "softbreak", "hardbreak")
                    and not (c.type == "text" and not c.content.strip())]
            if imgs and not rest:
                for c in imgs:
                    cap = "".join(x.content for x in (c.children or []))
                    append(image_node(int(c.attrGet("src")[6:]), cap))
                i += 3
                continue
            push({"type": "paragraph"})
        elif ty == "heading_open":
            push({"type": "heading", "attrs": {"level": int(t.tag[1])}})
        elif ty == "blockquote_open":
            push({"type": "blockquote"})
        elif ty == "bullet_list_open":
            push({"type": "bullet_list"})
        elif ty == "ordered_list_open":
            push({"type": "ordered_list", "attrs": {"start": int(t.attrGet("start") or 1), "order": int(t.attrGet("start") or 1)}})
        elif ty == "list_item_open":
            push({"type": "list_item"})
        elif ty.endswith("_close") and ty.split("_close")[0] in (
                "paragraph", "heading", "blockquote", "bullet_list", "ordered_list", "list_item"):
            node = stack.pop()
            if node["type"] in ("paragraph", "heading") and not node.get("content"):
                stack[-1]["content"].pop()
        elif ty in ("fence", "code_block"):
            code = t.content.rstrip("\n")
            if code:
                node = {"type": "codeBlock", "content": [{"type": "text", "text": code}]}
                if t.info.strip():
                    node["attrs"] = {"language": t.info.strip().split()[0]}
                append(node)
        elif ty == "hr":
            append({"type": "horizontal_rule"})
        elif ty == "table_open":
            a, b = t.map
            append({"type": "codeBlock", "content": [{"type": "text", "text": "\n".join(src_lines[a:b])}]})
            while tokens[i].type != "table_close":
                i += 1
        elif ty == "inline":
            stack[-1].setdefault("content", []).extend(inline_nodes(t.children or []))
        i += 1
    return root


def inline_nodes(children):
    out, marks = [], []

    def text(s, extra=()):
        if s:
            ms = [dict(m) for m in marks] + list(extra)
            out.append({"type": "text", "text": s, **({"marks": ms} if ms else {})})

    for c in children:
        ty = c.type
        if ty == "text":
            text(c.content)
        elif ty == "code_inline":
            text(c.content, [{"type": "code"}])
        elif ty == "softbreak":
            text(" ")
        elif ty == "hardbreak":
            out.append({"type": "hard_break"})
        elif ty in ("strong_open", "em_open", "s_open"):
            marks.append({"type": {"strong_open": "strong", "em_open": "em", "s_open": "strikethrough"}[ty]})
        elif ty == "link_open":
            marks.append({"type": "link", "attrs": {"href": c.attrGet("href")}})
        elif ty in ("strong_close", "em_close", "s_close", "link_close"):
            want = {"strong_close": "strong", "em_close": "em", "s_close": "strikethrough", "link_close": "link"}[ty]
            for j in range(len(marks) - 1, -1, -1):
                if marks[j]["type"] == want:
                    del marks[j]
                    break
        elif ty == "image":
            text("".join(x.content for x in (c.children or [])))
    return out


# ---------------------------------------------------------------- main

def prepare(path, fm, body, vault):
    md, images, h1 = normalize(body, path, vault)
    title = str(fm.get("title") or h1 or path.stem).strip()
    tags = fm.get("tags") or []
    if isinstance(tags, str):
        tags = [t.strip() for t in re.split(r"[,\s]+", tags) if t.strip()]
    post = {
        "rel": str(path.relative_to(VAULT)),
        "title": title,
        "slug": slugify(str(fm.get("slug") or title)),
        "description": str(fm.get("description") or "").strip(),
        "tags": [str(t).lstrip("#") for t in tags],
        "md": md,
        "images": images,
        "header_from_body": None,
    }
    if fm.get("cover"):
        post["header"] = vault.resolve(str(fm["cover"]), path.parent)
    elif images:
        post["header"] = 0
        post["header_from_body"] = 0
    else:
        post["header"] = None
    post["og"] = vault.resolve(str(fm["og_image"]), path.parent) if fm.get("og_image") else None
    return post


def main():
    ledger = json.loads(LEDGER_PATH.read_text()) if LEDGER_PATH.exists() else {}

    def save_ledger(msg):
        if DRY:
            return
        LEDGER_PATH.parent.mkdir(exist_ok=True)
        LEDGER_PATH.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n")
        commit_push(msg)

    vault = Vault(VAULT)
    n_notes = sum(1 for _ in vault.notes())
    log(f"vault loaded{'  [DRY RUN]' if DRY else ''}")
    if n_notes < 50:
        raise SystemExit("vault looks empty or partial, refusing to run")

    substack = None
    substack_err = None
    if DRY and "substack" in TARGETS:  # check the Substack login even when nothing is flagged
        try:
            substack = Substack()
            log(f"substack login ok")
        except Exception as e:
            substack_err = str(e)
            log(f"substack login FAILED: {e}")
    changed_notes, blog_changed = [], False

    for path in vault.notes():
        parsed = parse_note(path)
        if not parsed:
            continue
        fm, body = parsed
        want_blog = truthy(fm.get("blog")) and "blog" in TARGETS
        want_sub = truthy(fm.get("substack")) and "substack" in TARGETS
        if not (want_blog or want_sub):
            continue
        rel = str(path.relative_to(VAULT))
        when = as_date(fm.get("date"))
        if when and when > today_ist():
            log(f"- note {hashlib.sha1(rel.encode()).hexdigest()[:6]}: scheduled for {when}, skipping")
            continue
        updates, errors = {}, []
        try:
            post = prepare(path, fm, body, vault)
        except Exception as e:
            errors.append(str(e))
            post = None
        if post:
            entry = ledger.setdefault(post["slug"], {})
            if want_blog:
                try:
                    url, ch = build_blog(post, entry)
                    blog_changed |= ch
                    updates["blog_url"] = url
                    log(f"- note {hashlib.sha1(rel.encode()).hexdigest()[:6]}: blog {'updated' if ch else 'unchanged'} -> {url}")
                except Exception as e:
                    errors.append(f"blog: {e}")
            if want_sub:
                done = entry.get("substack") or fm.get("substack_url")
                if isinstance(done, dict) and done.get("state") == "publishing":
                    errors.append("substack: an earlier publish did not confirm. Check Substack; "
                                  "if the post is missing, remove it from .publisher/ledger.json to retry")
                elif isinstance(done, dict) and done.get("url"):
                    updates["substack_url"] = done["url"]
                elif done:
                    pass
                elif DRY:
                    log(f"- note {hashlib.sha1(rel.encode()).hexdigest()[:6]}: would publish to Substack and email subscribers")
                    if substack is None and substack_err is None:
                        try:
                            substack = Substack()
                            log(f"  substack login ok (user {substack.user_id})")
                        except Exception as e:
                            substack_err = str(e)
                    if substack_err:
                        errors.append(f"substack: {substack_err}")
                else:
                    try:
                        if substack is None and substack_err is None:
                            substack = Substack()
                        if substack_err:
                            raise RuntimeError(substack_err)
                        url = substack.publish(post, entry, save_ledger)
                        updates["substack_url"] = url
                        log(f"- note {hashlib.sha1(rel.encode()).hexdigest()[:6]}: substack published -> {url}")
                    except Exception as e:
                        if substack is None and substack_err is None:
                            substack_err = str(e)
                            errors.append(f"substack: {e}")
        # pin the URL: later title edits must update this post, not create a new one
        if post and not fm.get("slug") and (updates.get("blog_url") or updates.get("substack_url")):
            updates["slug"] = post["slug"]
        updates[ERR_KEY] = "; ".join(errors)[:300] if errors else None
        if errors:
            log(f"- note {hashlib.sha1(rel.encode()).hexdigest()[:6]}: ERROR {updates[ERR_KEY]}")
        if set_fm(path, updates):
            changed_notes.append(rel)

    # keep the scheduled workflow alive (GitHub pauses schedules after 60 idle days)
    last = HEARTBEAT.read_text().strip() if HEARTBEAT.exists() else ""
    if not DRY and (not last or (today_ist() - dt.date.fromisoformat(last)).days >= 30):
        HEARTBEAT.write_text(today_ist().isoformat() + "\n")

    save_ledger("publish from vault")
    if os.environ.get("CHANGED_NOTES"):
        Path(os.environ["CHANGED_NOTES"]).write_text("\n".join(changed_notes))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"blog_changed={'true' if blog_changed and not DRY else 'false'}\n")
    log(f"done: {len(changed_notes)} note(s) updated, blog changed: {blog_changed}")


if __name__ == "__main__":
    main()
