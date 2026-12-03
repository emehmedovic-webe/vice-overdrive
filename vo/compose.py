"""Feinschnitt im Format v3 aus einem Export-Ordner.

Erwartet <ordner>/_roh/source.mp4, <ordner>/_roh/words.json und <ordner>/edit.json:
{
  "streamer": "montanablack88",
  "start": 3.0, "end": 24.5,                  # Ausschnitt im Rohschnitt (12–30 s empfohlen)
  "headline": "Monte schaltet den Wachmann mit dem Elektroschocker aus ⚡",
  "bubbles": [{"start": 0.2, "end": 2.5, "text": "Erst ganz freundlich quatschen …"}],
  "punch": [{"start": 7.4, "end": 10.0, "text": "Gespräch beendet."}],
  "caption": "Monte quatscht den Wachmann freundlich an und greift dann zum Elektroschocker.",
  "tags": ["#gta6", "#montanablack", "#elektroschocker"],
  "facecam": {...}, "game_x": 203,           # optional, sonst aus config.json
  "layout": "split" | "pip" | "face",        # pip = Gameplay ganz, Facecam als Kasten oben; face = nur Gesicht (ohne Gameplay)
  "blur": [{"x": 700, "y": 950, "w": 540, "h": 100}],  # optional: eingebrannte Fremd-Untertitel verwischen
  "teaser": true | false | 12.3,             # Enis 2026-12-03: lautester Moment kurz vorne (Standard: automatisch)
  "outro": false                             # Standard ohne Abspann (Abspann senkt die Durchschau-Rate)
}
Zeiten von bubbles/punch relativ zum Ausschnittsanfang. Schreibt video.mp4 + caption.txt.
"""
from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

from . import allowlist
from .common import media_env
from .render import loudest_moment, teaser_window
from .split_render import censor, load_words, render_split

TEASER_SECONDS = 1.6  # Enis 2026-12-03: Höhepunkt in der ersten Sekunde, dann der Clip von vorn
from .texts import tiktok_caption_problems


def compose(folder: Path, cfg: dict) -> Path:
    folder = Path(folder)
    edit = json.loads((folder / "edit.json").read_text(encoding="utf-8"))
    entry = allowlist.find(cfg, edit["streamer"])
    if not entry:
        raise SystemExit(f"Streamer nicht in der Allowlist: {edit['streamer']}")
    facecam = edit.get("facecam") or entry.get("facecam")
    if not facecam:
        raise SystemExit("Keine Facecam-Box (edit.json oder config.json) – Format v3 nicht möglich.")
    start, end = float(edit.get("start", 0)), float(edit["end"])
    if not 0 < end - start <= 60:
        raise SystemExit("Ausschnitt muss zwischen 0 und 60 Sekunden lang sein.")
    caption = f"{censor(edit['caption'].strip())}\n\n{' '.join(edit['tags'])}"
    problems = tiktok_caption_problems(caption)
    if problems:
        raise SystemExit("Caption: " + " ".join(problems))
    r = cfg["render"]
    src = folder / "_roh" / "source.mp4"
    common = dict(facecam=facecam, game_x=edit.get("game_x", entry.get("game_x")), blur=edit.get("blur", []),
                  headline=edit["headline"], bubbles=[],  # Enis 2026-11-26: keine Text-Einblendungen mitten im Clip
                  punch=edit.get("punch", []), font=r.get("headline_font", "Inter Display"), max_bitrate="3M",
                  layout=edit.get("layout", "split"), hook=edit.get("hook"),
                  head_style=edit.get("head_style", "dark"))  # Enis 2026-11-26: D1 dark ist Standard
    words = load_words(folder / "_roh" / "words.json") if edit.get("subtitles", True) else []
    outro = float(r.get("outro_seconds", 2.5)) if edit.get("outro", False) else 0.0
    peak = _peak(src, start, end, edit.get("teaser", True))
    win = teaser_window(peak, start, end - start, TEASER_SECONDS) if peak is not None else None
    out = folder / "video.mp4"
    if not win:
        render_split(src, out, start=start, duration=end - start, words=words, outro_seconds=outro, **common)
    else:
        with tempfile.TemporaryDirectory(prefix="vo-teaser-") as tmp:
            t = Path(tmp)
            render_split(src, t / "teaser.mp4", start=win[0], duration=win[1], words=words, outro_seconds=0, **common)
            render_split(src, t / "main.mp4", start=start, duration=end - start, words=words, outro_seconds=outro,
                         **common)
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y", "-i", "teaser.mp4",
                            "-i", "main.mp4", "-filter_complex",
                            "[0:v]setsar=1[a];[1:v]setsar=1[b];[a][0:a][b][1:a]concat=n=2:v=1:a=1[v][au]",
                            "-map", "[v]", "-map", "[au]", "-c:v", "libx264", "-preset", "medium", "-crf", "21",
                            "-maxrate", "3M", "-bufsize", "3M", "-c:a", "aac", "-b:a", "160k",
                            "-movflags", "+faststart", str(out.resolve())],
                           cwd=t, check=True, env=media_env())
    (folder / "caption.txt").write_text(caption + "\n", encoding="utf-8")
    return out


def _peak(src: Path, start: float, end: float, teaser) -> float | None:
    """Zeitpunkt des Höhepunkts: fest aus edit.json (Zahl) oder lautester Moment im Ausschnitt."""
    if teaser is False:
        return None
    if isinstance(teaser, (int, float)) and not isinstance(teaser, bool):
        return start + float(teaser)
    with tempfile.TemporaryDirectory(prefix="vo-peak-") as tmp:
        cut = Path(tmp) / "cut.wav"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y", "-ss", str(start),
                        "-t", str(end - start), "-i", str(src), "-vn", "-ac", "1", "-ar", "48000", str(cut)],
                       check=False, env=media_env())
        if not cut.is_file():
            return None
        t = loudest_moment(cut)
    return None if t is None else start + t
