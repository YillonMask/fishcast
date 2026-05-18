#!/usr/bin/env python3
"""
build_site.py — turn a folder of `*-briefing.md` files into a styled static
site: one HTML page per briefing plus an index page, with an embedded audio
player on any day that has a matching `audio/YYYY-MM-DD-podcast.mp3`.

Usage:
    python build_site.py [briefings_dir]

`briefings_dir` defaults to `./briefings` (relative to this script). Output
HTML is written next to the source markdown.

Expects:
    <briefings_dir>/YYYY-MM-DD-briefing.md         source
    <briefings_dir>/audio/YYYY-MM-DD-podcast.mp3   optional, surfaces a player
    <repo_root>/styles.css                         inlined into each page

No external dependencies — pure stdlib.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
STYLES_FILE = ROOT / "styles.css"


# ----- inline markdown -----

def inline(s: str) -> str:
    """Convert inline markdown to HTML in a single pass.

    Order matters: code spans first (so their contents aren't reprocessed),
    then links (so bold/italic can still match inside link text), then bold,
    then italic. Italic regex requires single `*` not adjacent to another `*`
    so it doesn't fight with bold.
    """
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(
        r'\[([^\]]+)\]\(([^)]+)\)',
        lambda m: f'<a href="{m.group(2)}" target="_blank" rel="noopener">{m.group(1)}</a>',
        s,
    )
    s = re.sub(r'\*\*([^*]+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<!\*)\*([^*\n]+?)\*(?!\*)', r'<em>\1</em>', s)
    return s


def parse_frontmatter(text: str):
    """Extract YAML frontmatter as a flat dict. Only matches `---` on its
    own line. Returns ({}, text) if there's no frontmatter."""
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    raw = text[4:end]
    body = text[end + 5 :]
    fm = {}
    for line in raw.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm, body


# ----- block-level conversion -----

LIST_UL = re.compile(r'^[-*]\s+(.+)$')
LIST_OL = re.compile(r'^(\d+)\.\s+(.+)$')
HEADER = re.compile(r'^(#{1,6})\s+(.+)$')


def md_to_html(body: str) -> str:
    lines = body.split("\n")
    out: list[str] = []
    list_kind: str | None = None
    para: list[str] = []

    def flush_para():
        if para:
            out.append(f'<p>{inline(" ".join(para).strip())}</p>')
            para.clear()

    def close_list():
        nonlocal list_kind
        if list_kind:
            out.append(f"</{list_kind}>")
            list_kind = None

    for line in lines:
        stripped = line.rstrip()
        if not stripped.strip():
            flush_para()
            close_list()
            continue

        if stripped.strip() == "---":
            flush_para()
            close_list()
            out.append("<hr>")
            continue

        h = HEADER.match(stripped.strip())
        if h:
            flush_para()
            close_list()
            level = len(h.group(1))
            out.append(f"<h{level}>{inline(h.group(2))}</h{level}>")
            continue

        ol = LIST_OL.match(stripped.strip())
        if ol:
            flush_para()
            if list_kind != "ol":
                close_list()
                out.append("<ol>")
                list_kind = "ol"
            out.append(f"<li>{inline(ol.group(2))}</li>")
            continue

        ul = LIST_UL.match(stripped.strip())
        if ul:
            flush_para()
            if list_kind != "ul":
                close_list()
                out.append("<ul>")
                list_kind = "ul"
            out.append(f"<li>{inline(ul.group(1))}</li>")
            continue

        if list_kind:
            close_list()
        para.append(stripped.strip())

    flush_para()
    close_list()
    return "\n".join(out)


# ----- HTML templates -----

PAGE_JS = r"""
const root = document.documentElement;
const toggle = document.getElementById('themeToggle');
const icon = document.getElementById('themeIcon');
const text = document.getElementById('themeText');
const prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
let theme = prefersDark ? 'dark' : 'light';
applyTheme(theme);
toggle.addEventListener('click', () => {
  theme = theme === 'dark' ? 'light' : 'dark';
  applyTheme(theme);
});
function applyTheme(t) {
  if (t === 'dark') {
    root.setAttribute('data-theme', 'dark');
    icon.textContent = '◑'; text.textContent = 'Light';
  } else {
    root.removeAttribute('data-theme');
    icon.textContent = '◐'; text.textContent = 'Dark';
  }
}

const audio = document.querySelector('.audio-el');
if (audio) {
  const playBtn = document.querySelector('.audio-play');
  const playIcon = document.querySelector('.audio-icon-play');
  const backBtn = document.querySelector('.audio-back');
  const fwdBtn = document.querySelector('.audio-fwd');
  const track = document.querySelector('.audio-track');
  const progress = document.querySelector('.audio-progress');
  const buffered = document.querySelector('.audio-buffered');
  const curEl = document.querySelector('.audio-cur');
  const durEl = document.querySelector('.audio-dur');

  const fmt = (s) => {
    if (!isFinite(s)) return '--:--';
    const m = Math.floor(s / 60);
    const sec = Math.floor(s % 60).toString().padStart(2, '0');
    return m + ':' + sec;
  };

  const setPlaying = (isPlaying) => {
    playIcon.textContent = isPlaying ? '⏸' : '▶';
    playBtn.setAttribute('aria-label', isPlaying ? 'Pause' : 'Play');
  };

  playBtn.addEventListener('click', () => {
    if (audio.paused) { audio.play(); }
    else { audio.pause(); }
  });
  audio.addEventListener('play', () => setPlaying(true));
  audio.addEventListener('pause', () => setPlaying(false));
  audio.addEventListener('ended', () => setPlaying(false));

  backBtn.addEventListener('click', () => {
    audio.currentTime = Math.max(0, audio.currentTime - 10);
  });
  fwdBtn.addEventListener('click', () => {
    const dur = isFinite(audio.duration) ? audio.duration : audio.currentTime + 10;
    audio.currentTime = Math.min(dur, audio.currentTime + 10);
  });

  audio.addEventListener('timeupdate', () => {
    const ratio = audio.duration ? (audio.currentTime / audio.duration) : 0;
    progress.style.width = (ratio * 100) + '%';
    track.setAttribute('aria-valuenow', Math.round(ratio * 100));
    curEl.textContent = fmt(audio.currentTime);
  });
  audio.addEventListener('loadedmetadata', () => {
    durEl.textContent = fmt(audio.duration);
  });
  audio.addEventListener('progress', () => {
    if (audio.buffered.length && audio.duration) {
      const end = audio.buffered.end(audio.buffered.length - 1);
      buffered.style.width = ((end / audio.duration) * 100) + '%';
    }
  });

  track.addEventListener('click', (e) => {
    if (!audio.duration) return;
    const rect = track.getBoundingClientRect();
    const ratio = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
    audio.currentTime = ratio * audio.duration;
  });

  document.addEventListener('keydown', (e) => {
    if (e.altKey || e.metaKey || e.ctrlKey) return;
    const tag = e.target.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA' || e.target.isContentEditable) return;
    if (e.code === 'Space') { e.preventDefault(); playBtn.click(); }
    else if (e.code === 'ArrowLeft') { backBtn.click(); }
    else if (e.code === 'ArrowRight') { fwdBtn.click(); }
  });
}
"""

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{title}</title>
<meta name="description" content="{desc}" />
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,300;9..144,400;9..144,500;9..144,600;9..144,700&family=Geist:wght@300;400;500;600&family=Geist+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>{css}</style>
</head>
<body>
<nav>
  <div class="nav-inner">
    <a href="index.html" class="nav-brand">fishcast<span class="dot">.</span></a>
    <div class="nav-links">
      <a href="index.html">Briefings</a>
      <a href="https://github.com/YillonMask/fishcast" target="_blank" rel="noopener">GitHub</a>
      <button class="theme-toggle" id="themeToggle" aria-label="Toggle theme">
        <span id="themeIcon">◐</span>
        <span id="themeText">Dark</span>
      </button>
    </div>
  </div>
</nav>
"""

FOOT = """<footer>
  <div class="container">
    <span>Built with <a href="https://github.com/YillonMask/fishcast" style="color:inherit;text-decoration:none;border-bottom:1px solid var(--rule);">fishcast</a></span>
    <span><a href="index.html" style="color:inherit;text-decoration:none;border-bottom:1px solid var(--rule);">← All briefings</a></span>
  </div>
</footer>
<script>{js}</script>
</body>
</html>
"""


AUDIO_BLOCK_TEMPLATE = """
<section class="brief-audio" aria-label="Audio digest">
  <div class="container">
    <h2 class="brief-audio-title">Podcast</h2>
    <div class="audio-card">
      <div class="audio-controls">
        <button class="audio-btn audio-back" aria-label="Back 10 seconds" type="button">
          <span class="audio-icon">&#9194;</span><span class="audio-num">10</span>
        </button>
        <button class="audio-btn audio-play" aria-label="Play" type="button">
          <span class="audio-icon-play">&#9654;</span>
        </button>
        <button class="audio-btn audio-fwd" aria-label="Forward 10 seconds" type="button">
          <span class="audio-num">10</span><span class="audio-icon">&#9193;</span>
        </button>
        <div class="audio-track" role="progressbar" aria-label="Audio progress" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0">
          <div class="audio-buffered"></div>
          <div class="audio-progress"></div>
        </div>
        <div class="audio-time">
          <span class="audio-cur">0:00</span> / <span class="audio-dur">--:--</span>
        </div>
      </div>
      <p class="audio-caption">AI-generated audio digest &middot; voiced by Fish Audio TTS</p>
      <audio class="audio-el" preload="metadata" src="audio/{audio_filename}"></audio>
    </div>
  </div>
</section>
"""


def audio_block(audio_filename: str | None) -> str:
    if not audio_filename:
        return ""
    return AUDIO_BLOCK_TEMPLATE.format(audio_filename=audio_filename)


def render_briefing(date_str: str, tags: str, body_html: str, audio_filename: str | None, css: str) -> str:
    title = f"Briefing — {date_str}"
    head = HEAD.format(
        title=f"{title} · fishcast",
        desc=f"Daily briefing for {date_str}.",
        css=css,
    )
    tag_html = ""
    if tags:
        cleaned = tags.strip().lstrip("[").rstrip("]")
        for t in [x.strip().strip('"').strip("'") for x in cleaned.split(",")]:
            if t:
                tag_html += f'<span class="tag">{t}</span>'

    header = f"""
<header class="brief-head">
  <div class="container">
    <div class="brief-eyebrow">Briefing</div>
    <h1>{date_str} <em>·</em> daily signal</h1>
    <div class="brief-meta">{tag_html}</div>
  </div>
</header>
{audio_block(audio_filename)}
<main class="prose">
  <div class="container">
    {body_html}
  </div>
</main>
"""
    foot = FOOT.format(js=PAGE_JS)
    return head + header + foot


def render_index(entries, css: str) -> str:
    """entries: list of (date_str, tags, filename, has_audio)"""
    head = HEAD.format(
        title="Briefings · fishcast",
        desc="Daily briefings rendered by fishcast.",
        css=css,
    )
    head = head.replace(
        '<a href="index.html">Briefings</a>',
        '<a href="index.html" style="color:var(--accent);">Briefings</a>',
    )
    rows = []
    for date_str, tags, fname, has_audio in entries:
        tag_str = ""
        if tags:
            cleaned = tags.strip().lstrip("[").rstrip("]")
            tag_list = [x.strip().strip('"').strip("'") for x in cleaned.split(",")]
            tag_str = " · ".join(t for t in tag_list if t)
        audio_badge = '<span class="audio-badge" aria-label="Audio available">♫ Audio</span>' if has_audio else ""
        rows.append(
            f"""<div class="brief-row">
  <div class="date">{date_str}</div>
  <div>
    <a href="{fname}">Briefing — {date_str}</a>{audio_badge}
    <div class="tags">{tag_str}</div>
  </div>
</div>"""
        )
    body = f"""
<header class="brief-head">
  <div class="container">
    <div class="brief-eyebrow">Daily Signal</div>
    <h1>Daily <em>briefings</em>.</h1>
    <p style="font-size:17px;color:var(--ink-soft);max-width:560px;line-height:1.6;margin-top:8px;">
      Pre-curated daily reads, with an optional AI-voiced audio digest for each.
    </p>
  </div>
</header>
<main class="brief-list">
  <div class="container">
    {''.join(rows) if rows else '<p style="color:var(--ink-muted);">No briefings yet.</p>'}
  </div>
</main>
"""
    foot = FOOT.format(js=PAGE_JS)
    return head + body + foot


def main(briefings_dir: str | None = None) -> None:
    if briefings_dir is None:
        brief_dir = ROOT / "briefings"
    else:
        brief_dir = Path(briefings_dir).resolve()

    if not brief_dir.exists():
        print(f"error: {brief_dir} does not exist", file=sys.stderr)
        sys.exit(1)

    if not STYLES_FILE.exists():
        print(f"error: {STYLES_FILE} not found", file=sys.stderr)
        sys.exit(1)

    css = STYLES_FILE.read_text(encoding="utf-8")
    audio_dir = brief_dir / "audio"

    md_files = sorted(brief_dir.glob("*-briefing.md"), reverse=True)
    if not md_files:
        print("no *-briefing.md files found")
        return

    entries: list[tuple[str, str, str, bool]] = []
    for md_path in md_files:
        text = md_path.read_text(encoding="utf-8")
        fm, body = parse_frontmatter(text)
        date_str = fm.get("date", md_path.stem.replace("-briefing", ""))
        tags = fm.get("tags", "")
        body_html = md_to_html(body)
        mp3_path = audio_dir / f"{date_str}-podcast.mp3"
        audio_filename = f"{date_str}-podcast.mp3" if mp3_path.exists() else None
        html = render_briefing(date_str, tags, body_html, audio_filename, css)
        out_path = md_path.with_suffix(".html")
        out_path.write_text(html, encoding="utf-8")
        print(f"  built {out_path.relative_to(brief_dir.parent)}")
        entries.append((date_str, tags, out_path.name, audio_filename is not None))

    index_path = brief_dir / "index.html"
    index_path.write_text(render_index(entries, css), encoding="utf-8")
    print(f"  built {index_path.relative_to(brief_dir.parent)}")
    print(f"done — {len(entries)} briefing(s)")


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    main(arg)
