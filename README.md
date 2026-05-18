# 🐟 fishcast

**English** · [中文](./README.zh-CN.md)

> Turn your daily news briefing into a podcast, automatically. Markdown in,
> AI-voiced MP3 + a clean static site out. Built around [Fish Audio][fish]
> for the TTS layer — works especially well for Chinese / English
> code-switching content.

[fish]: https://fish.audio

**Live demo:** [yillonmask.github.io/briefings/](https://yillonmask.github.io/briefings/) — daily AI / AEC / wearables briefings with audio digests.

---

## What it does

```
┌────────────────────────┐
│  daily-briefing prompt │   1. Claude writes a markdown briefing
│  (Claude Code / Web)   │
└─────────┬──────────────┘
          │  YYYY-MM-DD-briefing.md
          ▼
┌────────────────────────┐
│  podcast-script.md     │   2. You (or Claude) rewrite the briefing into
│  (TTS-friendly rewrite)│      a TTS-friendly script (no URLs, dollar
└─────────┬──────────────┘      amounts spoken out, etc.)
          │
          ▼
┌────────────────────────┐
│  tts.py                │   3. Fish Audio renders it to MP3 (one API call)
│  (Fish Audio)          │
└─────────┬──────────────┘
          │  YYYY-MM-DD-podcast.mp3
          ▼
┌────────────────────────┐
│  build_site.py         │   4. Render briefings + audio player into static
│  (markdown → HTML)     │      HTML pages with an index
└─────────┬──────────────┘
          │
          ▼
       publish.sh         5. Copy artefacts into your site folder, build,
                             optionally git push to GitHub Pages
```

The four pieces are independent — you can use just the TTS, just the static
site builder, or the whole pipeline.

---

## Quickstart

### 1. Clone + install

```bash
git clone https://github.com/YillonMask/fishcast.git
cd fishcast

# Put the venv OUTSIDE any cloud-synced folder (OneDrive / iCloud / Dropbox).
python3 -m venv ~/.venvs/fishcast
source ~/.venvs/fishcast/bin/activate
pip install -r requirements.txt
```

### 2. Get a Fish Audio API key

Sign up at <https://fish.audio>, generate an API key, then export it
in your shell (don't commit it):

```bash
export FISH_API_KEY="sk_..."
```

For convenience, you can add the `export` to your `~/.zshrc` so it's set
in every shell. **Never put it in a file inside this repo.**

### 3. Generate audio from a script

```bash
python tts.py examples/2026-05-18-podcast-script.md
# → examples/2026-05-18-podcast.mp3
```

The example script is ~8 minutes of Chinese tech briefing — a good test
of code-switching with English proper nouns.

### 4. Build the site

```bash
mkdir -p briefings/audio
cp examples/2026-05-18-briefing.md briefings/
mv examples/2026-05-18-podcast.mp3 briefings/audio/

python build_site.py
# → briefings/index.html
# → briefings/2026-05-18-briefing.html (with embedded audio player)
```

Open `briefings/index.html` in a browser.

### 5. Automate (optional)

Edit the config block at the top of `publish.sh` to point at your source
folder (where the prompt writes briefings) and your site folder (where the
generated HTML should land). Then:

```bash
./publish.sh                  # publishes today's briefing
./publish.sh 2026-05-18       # publishes a specific date
GIT_PUSH=1 ./publish.sh       # also commits + pushes the site repo
```

---

## Fish Audio practical guide

The reason this project exists in the first place is that Fish Audio's
TTS handles Chinese / English code-switching better than the alternatives
I tried (Google, ElevenLabs, OpenAI), and the API is dead simple. Some
practical notes from running it daily:

### Why Fish Audio

- **Chinese / English code-switching.** Embedded English proper nouns in
  Chinese sentences (e.g. "Anthropic 把 agent 单独计价了") sound natural,
  not transliterated.
- **Affordable.** Per-character pricing — a ~2,000-character briefing
  costs cents to render.
- **One API call per script.** No length cap that matters for podcast
  content; prosody plans across paragraph boundaries.
- **Public voice library.** Hundreds of pre-made voices, each with a
  32-character hex ID you can drop straight into the SDK.

### API key

Sign up → API keys → create one. Then `export FISH_API_KEY="..."` in your
shell. The SDK reads `FISH_API_KEY` from the environment automatically;
you never pass it as a function argument.

If the key leaks (chat transcripts, accidental commit, screen share),
**rotate it immediately** in the Fish Audio dashboard.

### Choosing a voice

Voice IDs look like `59cb5986671546eaa6ca8ae6f29f6d22` (32 hex chars).
The default in this repo is Fish Audio's **s1 model** voice picked for
clean CN/EN code-switching. Override at any time:

```bash
export FISH_VOICE_ID="<your-voice-id>"
python tts.py script.md
```

Or use the playground at <https://fish.audio> to audition voices before
committing. When testing a candidate voice:

1. Throw it a paragraph **heavy in English proper nouns** (the Watchlist
   section of the example is good — Anthropic, OpenAI, Cursor, Devin,
   LangChain). Many voices mangle one or two; some sound robotic on the
   switches.
2. Throw it **numbers + units in Chinese** (`50 亿美元`, `7400.96`,
   `-1.54%`). If they come out wrong, convert to fully-spoken Chinese
   in your script.
3. Listen to **a full minute**, not 10 seconds. Some voices drift in
   prosody on longer scripts.

### Latency modes

`TTSConfig(latency=...)` accepts:

| Mode       | What you get                                                  |
|------------|---------------------------------------------------------------|
| `low`      | Fastest. Some loss in prosody — fine for short replies.       |
| `balanced` | **Default in this repo.** Good prosody, reasonable speed.     |
| `normal`   | Highest quality. Use for archival / podcast publication.      |

Set via `FISH_LATENCY` env var if you want to override.

### Format

The repo writes `.mp3` (`TTSConfig(format="mp3")`). Fish Audio also
supports `wav` and `opus`. MP3 is the right default for a podcast — small,
universal, embeds cleanly in an HTML `<audio>` tag. Switch in `tts.py` if
you have a reason.

### Cost (rough — check current pricing)

Fish Audio bills per character. As of 2026 their published rates put a
typical ~2,000-character daily briefing at **single-digit US cents**.
A month of daily podcasts is roughly the price of one cup of coffee.
Verify on <https://fish.audio/pricing>.

### Code-switching tips

The script you send to TTS is **not** the briefing — it's a rewritten
spoken-form version. The rewrite rules that matter:

- **Strip ALL URLs and markdown** (`[](){}`, `**`, `##`, etc.).
- **Dollar amounts → Chinese spoken form:** `$5B` → `50 亿美元`,
  `$220M` → `2.2 亿美元`, `$75M` → `7500 万美元`.
- **Indices:** `S&P 500` → `标普 500`, `NASDAQ` → `纳斯达克`.
- **Dates:** `5/13` → `5 月 13 日`.
- **Expand abbreviations on first use:** `CGM` → `连续血糖监测 CGM`,
  `BIM` → `建筑信息模型 BIM`, `AEC` → `建筑工程施工 AEC`,
  `ARR` → `年化经常性收入`.
- **Keep company / product proper nouns in English** — Fish Audio
  code-switches well when the surrounding text is clean.
- **Bullets → flowing paragraphs** with spoken transitions
  (`先聊...`, `接下来...`, `最后...`).

`examples/podcast-script.md` shows the convention end to end. The
briefing → script rewrite is currently hand-curated (or done by Claude
in conversation); automating it is a known open problem — see TODOs
below.

### One call vs chunked

`tts.py` sends the whole script to Fish Audio in one API call. The
chunked alternative (one call per paragraph, then concatenate the MP3
bytes) is **not** in this repo because:

- Fish Audio has no length cap that matters for podcast content.
- One call lets the model plan prosody across paragraph boundaries.
  Chunked outputs have audible seams.
- One API call is faster and cheaper than 15–20 sequential ones.

The earlier chunked design we tried was over-engineered for hypothetical
resumability needs. If you genuinely need that (very long scripts,
unreliable network, want to regenerate just one paragraph), add it back
behind a flag — but start with the single-call path.

---

## Architecture

```
fishcast/
├── README.md              # this file
├── LICENSE                # MIT
├── requirements.txt       # one dep: fish-audio-sdk
│
├── tts.py                 # script.md → mp3 via Fish Audio
├── build_site.py          # briefings/*.md → briefings/*.html + index
├── publish.sh             # source → site folder → build → git push
├── styles.css             # the site theme (edit freely)
│
├── prompts/
│   └── daily-briefing.md  # example Claude prompt that writes briefings
│
└── examples/
    ├── briefing.md        # one full real briefing
    └── podcast-script.md  # its TTS-ready rewrite
```

**Design choices worth knowing:**

- **CSS is a separate file** (`styles.css`), inlined by `build_site.py`.
  Fork-friendly: edit one file to retheme.
- **No build framework, no JS framework.** Pure stdlib Python + vanilla
  CSS + 1 small JS block for the audio player. The whole repo is ~600
  lines outside the markdown.
- **`publish.sh` is shell, not Python.** Easier to read, easier to fork,
  easier to wire into cron / GitHub Actions later.
- **`source` and `site` directories are decoupled.** Your raw briefings
  can live in OneDrive / Dropbox / wherever; the site repo can be a clean
  git working tree elsewhere.

---

## Customization

### Change the look

Edit `styles.css`. CSS variables at the top control the theme. The
default is warm cream + dark mode toggle with Fraunces serif + Geist
sans + Geist Mono.

### Change the nav / brand

Search `HEAD = """` in `build_site.py`. The nav bar HTML is a single
template — swap the brand, links, and footer to suit your site.

### Add to an existing portfolio site

Point `SITE_DIR` (in `publish.sh`) at your portfolio repo's directory.
The script writes `briefings/` as a subfolder, so it slots in alongside
your existing `index.html`. (That's exactly how this repo's
[live demo](https://yillonmask.github.io/) works — fishcast lives next
to a hand-rolled portfolio site.)

### Use a different LLM for the prompt

The example prompt in `prompts/daily-briefing.md` is written for Claude
(it expects `web_search` + `web_fetch` tools). Adapt the syntax for
your LLM's tool calls if needed; the rest of the pipeline is
LLM-agnostic.

---

## Roadmap / known limitations

- **Briefing → script rewrite is manual.** Today, Claude (or the user)
  rewrites the briefing into a TTS-friendly spoken script. Automating
  this with a second prompt-call is the obvious next step.
- **No RSS feed.** A real podcast needs an RSS feed for Apple Podcasts /
  Spotify ingestion. Adding `rss.xml` generation to `build_site.py` is
  on the list.
- **Voice / latency are per-run env vars.** A `config.toml` would be
  nicer if you have multiple voice profiles (Chinese vs. English-only
  daily, weekend deep-dive, etc.).
- **English-only briefings work** but aren't the primary target. If you
  want pure-English podcasts, you may prefer ElevenLabs or OpenAI TTS;
  the rest of the pipeline (`build_site.py`, `publish.sh`) is unaffected.

---

## License

MIT. See [LICENSE](./LICENSE).

Built by [@YillonMask](https://github.com/YillonMask) with a lot of
help from Claude Code.
