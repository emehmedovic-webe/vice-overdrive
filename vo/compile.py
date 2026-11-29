"""Compilation über 60 Sekunden aus mehreren fertigen Feinschnitten (Enis 2026-11-29).

Warum: TikTok bezahlt im Creator Rewards Program nur Videos über einer Minute, und eigene
Einordnung zwischen den Szenen macht den Inhalt origineller als ein einzelner Streamer-Ausschnitt.

Erwartet <ordner>/compile.json:
{
  "parts": [
    {"folder": "../37_trymacs_seekuh", "label": "#3", "comment": "Erst Angst vor Haien, dann Seekuh"},
    ...
  ],
  "caption": "Drei GTA-6-Momente vom Wochenende: Seekuh, Kofferjob und eine Höllen-Mission.",
  "tags": ["#gta6", "#trymacs", "#gta6momente", "#gaming"],
  "card_seconds": 1.5
}
Jeder Teil-Ordner ist ein normaler compose-Ordner (edit.json + _roh/). Vor jedem Teil kommt eine kurze
Zwischenkarte mit Label und eigenem Kommentar, am Ende einmal der Abspann. Schreibt video.mp4 + caption.txt.
"""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

from . import allowlist
from .split_render import (_HEADER, _esc, _run, _ts, ASSETS, censor, load_words, render_split, wrap,
                           write_outro_ass)
from .texts import tiktok_caption_problems

MIN_SECONDS = 61.0  # Creator Rewards zählt nur Videos über 1 Minute
MAX_SECONDS = 180.0
_ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "3M", "-bufsize", "3M",
        "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2"]


def write_card_ass(path: Path, seconds: float, label: str, comment: str, font: str = "Inter Display") -> None:
    end = _ts(seconds)
    lines = [f"Dialogue: 1,0:00:00.00,{end},Big,,0,0,0,,{{\\pos(540,800)\\fs170\\fscx60\\fscy60\\t(0,200,\\fscx110\\fscy110)"
             f"\\t(200,320,\\fscx100\\fscy100)}}{_esc(label)}"]
    if comment:
        lines.append(f"Dialogue: 1,0:00:00.00,{end},Small,,0,0,0,,{{\\pos(540,1040)\\fs72\\bord6\\alpha&HFF&\\t(120,320,\\alpha&H00&)}}"
                     f"{_esc(wrap(comment, 22))}")
    path.write_text(_HEADER.format(font=font) + "\n".join(lines) + "\n", encoding="utf-8")


def _card(t: Path, name: str, seconds: float, ass: str) -> str:
    of = ("[0:v]scale=-2:1920,crop=1080:1920,boxblur=30:2,eq=brightness=-0.35,"
          f"fps=30,ass={ass},setsar=1,format=yuv420p[v]")
    _run(["-loop", "1", "-t", str(seconds), "-i", str(ASSETS / "car.jpg"),
          "-f", "lavfi", "-t", str(seconds), "-i", "anullsrc=r=48000:cl=stereo",
          "-filter_complex", of, "-map", "[v]", "-map", "1:a", "-t", str(seconds), *_ENC, name], t)
    return name


def _outro(t: Path, seconds: float, font: str) -> str:
    write_outro_ass(t / "outro.ass", seconds, font)
    of = ("[0:v]split[c1][c2];[c1]scale=-2:1920,crop=1080:1920,boxblur=30:2,eq=brightness=-0.25[bg];"
          "[c2]scale=1080:-2[img];[bg][img]overlay=0:(H-h)/2-60[b2];[1:v]scale=330:-1[lg];"
          "[b2][lg]overlay=(W-w)/2:200,fps=30,ass=outro.ass,setsar=1,format=yuv420p[v]")
    _run(["-loop", "1", "-t", str(seconds), "-i", str(ASSETS / "car.jpg"),
          "-loop", "1", "-t", str(seconds), "-i", str(ASSETS / "logo.png"),
          "-f", "lavfi", "-t", str(seconds), "-i", "anullsrc=r=48000:cl=stereo",
          "-filter_complex", of, "-map", "[v]", "-map", "2:a", "-t", str(seconds), *_ENC, "outro.mp4"], t)
    return "outro.mp4"


def planned_seconds(parts: list[dict], card_seconds: float, outro_seconds: float) -> float:
    return sum(p["end"] - p["start"] + card_seconds for p in parts) + outro_seconds


def compile_parts(folder: Path, cfg: dict) -> Path:
    folder = Path(folder).resolve()
    spec = json.loads((folder / "compile.json").read_text(encoding="utf-8"))
    r = cfg["render"]
    font = r.get("headline_font", "Inter Display")
    outro_s = float(r.get("outro_seconds", 2.5))
    card_s = float(spec.get("card_seconds", 1.2))
    caption = f"{censor(spec['caption'].strip())}\n\n{' '.join(spec['tags'])}"
    problems = tiktok_caption_problems(caption)
    if problems:
        raise SystemExit("Caption: " + " ".join(problems))
    parts = []
    for p in spec["parts"]:
        pf = (folder / p["folder"]).resolve()
        edit = json.loads((pf / "edit.json").read_text(encoding="utf-8"))
        entry = allowlist.find(cfg, edit["streamer"])
        if not entry:
            raise SystemExit(f"Streamer nicht in der Allowlist: {edit['streamer']}")
        facecam = edit.get("facecam") or entry.get("facecam")
        if not facecam:
            raise SystemExit(f"Keine Facecam-Box für {pf.name}.")
        parts.append({**p, "dir": pf, "edit": edit, "entry": entry, "facecam": facecam,
                      "start": float(edit.get("start", 0)), "end": float(edit["end"])})
    total = planned_seconds(parts, card_s, outro_s)
    if not MIN_SECONDS <= total <= MAX_SECONDS:
        raise SystemExit(f"Compilation wäre {total:.1f} s lang – nötig sind {MIN_SECONDS:.0f}–{MAX_SECONDS:.0f} s "
                         "(unter 1 Minute zählt nicht für Creator Rewards).")
    with tempfile.TemporaryDirectory(prefix="vo-compile-") as tmp:
        t = Path(tmp)
        files = []
        for i, p in enumerate(parts):
            write_card_ass(t / f"card{i}.ass", card_s, p.get("label", f"#{len(parts) - i}"), p.get("comment", ""), font)
            files.append(_card(t, f"card{i}.mp4", card_s, f"card{i}.ass"))
            e = p["edit"]
            render_split(p["dir"] / "_roh" / "source.mp4", t / f"part{i}.mp4", start=p["start"],
                         duration=p["end"] - p["start"], facecam=p["facecam"],
                         game_x=e.get("game_x", p["entry"].get("game_x")), blur=e.get("blur", []),
                         headline=e["headline"],
                         words=load_words(p["dir"] / "_roh" / "words.json") if e.get("subtitles", True) else [],
                         punch=e.get("punch", []), outro_seconds=0, font=font, max_bitrate="3M",
                         layout=e.get("layout", "split"), hook=e.get("hook"), head_style=e.get("head_style", "dark"))
            files.append(f"part{i}.mp4")
        files.append(_outro(t, outro_s, font))
        inputs = [x for f in files for x in ("-i", f)]
        n = len(files)
        concat = ("".join(f"[{i}:v]setsar=1,fps=30[v{i}];" for i in range(n))
                  + "".join(f"[v{i}][{i}:a]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]")
        out = folder / "video.mp4"
        _run([*inputs, "-filter_complex", concat, "-map", "[v]", "-map", "[a]", *_ENC,
              "-movflags", "+faststart", str(out)], t)
    (folder / "caption.txt").write_text(caption + "\n", encoding="utf-8")
    return out
