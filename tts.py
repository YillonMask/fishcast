#!/usr/bin/env python3
"""
tts.py — convert a podcast script `.md` to `.mp3` via Fish Audio TTS.

Sends the whole script in one API call. Fish Audio has no relevant length cap
and single-call rendering gives smoother prosody across paragraph boundaries
than concatenated chunks.

Usage:
    export FISH_API_KEY="sk_..."          # never commit this
    export FISH_VOICE_ID="..."            # optional, defaults to s1 voice below
    python tts.py path/to/script.md       # writes path/to/script.mp3 (or
                                          # <stem-without-"-script">.mp3)

Required env:
    FISH_API_KEY    Your Fish Audio API key.

Optional env:
    FISH_VOICE_ID   Voice ID to render with (32-char hex). Defaults to a
                    Fish Audio s1 model voice picked for CN/EN code-switching.
    FISH_LATENCY    "balanced" (default), "low", or "normal".
                    See README for tradeoffs.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from fishaudio import FishAudio
from fishaudio.types import TTSConfig
from fishaudio.utils import save

# Default voice. Fish Audio s1 model, picked for clean CN/EN code-switching
# (handles English proper nouns embedded in Chinese sentences without distortion).
# Override per-run via FISH_VOICE_ID env var.
DEFAULT_VOICE_ID = "59cb5986671546eaa6ca8ae6f29f6d22"

DEFAULT_LATENCY = "balanced"


def strip_frontmatter(text: str) -> str:
    """Strip YAML frontmatter. Only matches `---` on its own line, so values
    that contain `---` mid-line (e.g. `notes: see ---`) won't confuse it."""
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].rstrip() != "---":
        return text
    for i in range(1, len(lines)):
        if lines[i].rstrip() == "---":
            return "".join(lines[i + 1:]).strip()
    return text  # no closing fence — treat as plain text


def output_path_for(script_file: Path) -> Path:
    """`2026-05-18-podcast-script.md` → `2026-05-18-podcast.mp3`.
    Any other `.md` → same stem with `.mp3`."""
    stem = script_file.stem
    if stem.endswith("-podcast-script"):
        stem = stem[: -len("-script")]
    return script_file.parent / f"{stem}.mp3"


def main(script_path: str) -> None:
    if not os.environ.get("FISH_API_KEY"):
        print("error: FISH_API_KEY not set. Get one at https://fish.audio.", file=sys.stderr)
        sys.exit(1)

    script_file = Path(script_path).resolve()
    if not script_file.exists():
        print(f"error: {script_file} does not exist", file=sys.stderr)
        sys.exit(1)

    body = strip_frontmatter(script_file.read_text(encoding="utf-8"))
    if not body.strip():
        print(f"error: {script_file.name} has no script body", file=sys.stderr)
        sys.exit(1)

    voice_id = os.environ.get("FISH_VOICE_ID", DEFAULT_VOICE_ID)
    latency = os.environ.get("FISH_LATENCY", DEFAULT_LATENCY)
    output = output_path_for(script_file)

    print(f"Script:  {script_file.name} ({len(body)} chars)")
    print(f"Voice:   {voice_id}")
    print(f"Latency: {latency}")
    print(f"Output:  {output.name}")
    print("Generating ...", end=" ", flush=True)

    client = FishAudio()  # reads FISH_API_KEY from env
    config = TTSConfig(reference_id=voice_id, format="mp3", latency=latency)
    audio = client.tts.convert(text=body, config=config)
    save(audio, str(output))

    size_mb = output.stat().st_size / 1024 / 1024
    print(f"done. {size_mb:.2f} MB")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python tts.py <script.md>", file=sys.stderr)
        sys.exit(2)
    main(sys.argv[1])
