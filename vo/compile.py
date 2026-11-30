"""Compilation über 60 Sekunden aus mehreren fertigen Feinschnitten (Enis 2026-11-29).

Warum: TikTok bezahlt im Creator Rewards Program nur Videos über einer Minute, und eigene
Einordnung zwischen den Szenen macht den Inhalt origineller als ein einzelner Streamer-Ausschnitt.

Aufbau (Enis 2026-11-29: „am Anfang muss was Spannendes kommen“, keine leeren Karten):
1. Teaser: 2–3 s aus dem stärksten Moment, darüber groß Titel + Untertitel als Hook.
2. Teile im Countdown. In den ersten Sekunden jedes Teils fliegt ein Banner „PLATZ n“ mit eigenem
   Kommentar über das laufende Video, oben links bleibt ein kleines Abzeichen „#n“ stehen.
3. Einmal der Abspann.

Erwartet <ordner>/compile.json:
{
  "title": "3 GTA-6-Momente von Trymacs",
  "subtitle": "Platz 1 ist die pure Hölle",
  "teaser": {"part": 2, "at": 6.0, "seconds": 2.5},     # Teil-Index (0-basiert), Sekunde im Teil
  "parts": [
    {"folder": "../37_trymacs_seekuh", "label": "PLATZ 3", "badge": "#3", "comment": "Angst vor Haien …"},
    ...
  ],
  "caption": "…", "tags": ["#gta6", "#trymacs", "#gta6momente", "#gaming"]
}
Jeder Teil-Ordner ist ein normaler compose-Ordner (edit.json + _roh/). Schreibt video.mp4 + caption.txt.
"""
from __future__ import annotations

import json
import re
import tempfile
from pathlib import Path

from . import allowlist
from .split_render import (_HEADER, _esc, _run, _ts, ASSETS, censor, load_words, render_split, wrap,
                           write_outro_ass)
from .texts import tiktok_caption_problems

MIN_SECONDS = 61.0  # Creator Rewards zählt nur Videos über 1 Minute
MAX_SECONDS = 180.0
BANNER_SECONDS = 3.8
_ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "3M", "-bufsize", "3M",
        "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2"]
_POP = "\\fscx30\\fscy30\\t(0,180,\\fscx112\\fscy112)\\t(180,300,\\fscx100\\fscy100)"


_NUM = re.compile(r"(?<![\w-])(#?\d+)(?![\w-])")


def _accent(text: str) -> str:
    """Zahlen wie „3“ oder „#1“ pink – wie der Streamer-Name in der D1-Überschrift."""
    return _NUM.sub(lambda m: f"{{\\1c&HA01EFF&}}{m.group(1)}{{\\1c&HFFFFFF&}}", text)


def _box(text: str, y: int, end: str, start: str = "0:00:00.00", extra: str = "", fs: int = 0,
         pos: str = "") -> list[str]:
    """Schwarzer Kasten mit pinkem Rahmen (wie die D1-Überschrift) – Enis 2026-11-29: alle Texte einheitlich so."""
    tags = (pos or f"\\pos(540,{y})") + (f"\\fs{fs}" if fs else "") + extra
    return [f"Dialogue: 4,{start},{end},HeadFrame,,0,0,0,,{{{tags}}}{text}",
            f"Dialogue: 5,{start},{end},HeadDark,,0,0,0,,{{{tags}}}{_accent(text)}"]


def write_banner_ass(path: Path, duration: float, label: str, badge: str, comment: str,
                     font: str = "Inter Display", flash_out: bool = False) -> None:
    """Banner über den ersten Sekunden eines Teils + kleines Abzeichen für den ganzen Teil."""
    b_end = _ts(min(BANNER_SECONDS, duration))
    lines = _box(_esc(label.upper()), 1150, b_end, extra=f"\\fad(0,250){_POP}", fs=104)
    if comment:
        lines += _box(_esc(wrap(comment, 26)), 1310, b_end, start="0:00:00.15", extra="\\fad(120,250)", fs=58)
    if badge:
        lines += _box(_esc(badge), 0, _ts(duration), pos="\\an7\\pos(46,46)", fs=52)
    if flash_out:  # weißer Blitz aus dem Teaser blendet hier aus
        lines.append(_flash("0:00:00.00", _ts(0.35), "\\fad(0,300)"))
    path.write_text(_HEADER.format(font=font) + "\n".join(lines) + "\n", encoding="utf-8")


FLASH_SECONDS = 0.35  # Enis 2026-11-29: kein kurzer scharfer Schnipsel mehr – Blitz führt direkt in Platz 3


def write_title_ass(path: Path, seconds: float, title: str, subtitle: str, font: str = "Inter Display") -> None:
    """Titel über dem unscharfen Teaser; am Ende fliegt er raus und ein weißer Blitz blendet auf."""
    ms_out = int((seconds - FLASH_SECONDS) * 1000)
    end = _ts(seconds)
    exit_ = f"\\t({ms_out - 250},{ms_out + 150},\\fscx170\\fscy170\\alpha&HFF&)"
    lines = _box(_esc(wrap(title.upper(), 18)), 820, end, extra=f"{_POP}{exit_}", fs=88)
    if subtitle:
        lines += _box(_esc(wrap(subtitle, 26)), 1030, end, start="0:00:00.30",
                      extra=f"\\fad(150,0)\\t({ms_out - 250},{ms_out + 100},\\alpha&HFF&)", fs=60)
    lines.append(_flash(_ts(seconds - FLASH_SECONDS), end, "\\fad(300,0)"))
    path.write_text(_HEADER.format(font=font) + "\n".join(lines) + "\n", encoding="utf-8")


def _flash(start: str, end: str, fade: str) -> str:
    return (f"Dialogue: 9,{start},{end},Big,,0,0,0,,{{\\an7\\pos(0,0)\\p1\\bord0\\shad0\\1c&HFFFFFF&{fade}}}"
            "m 0 0 l 1080 0 1080 1920 0 1920{\\p0}")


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


def planned_seconds(parts: list[dict], teaser_seconds: float, outro_seconds: float) -> float:
    return sum(p["end"] - p["start"] for p in parts) + teaser_seconds + outro_seconds


def compile_parts(folder: Path, cfg: dict) -> Path:
    folder = Path(folder).resolve()
    spec = json.loads((folder / "compile.json").read_text(encoding="utf-8"))
    r = cfg["render"]
    font = r.get("headline_font", "Inter Display")
    outro_s = float(r.get("outro_seconds", 2.5))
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
    teaser = spec.get("teaser") or {}
    teaser_s = float(teaser.get("seconds", 2.5)) if spec.get("title") else 0.0
    if teaser_s:
        tp = parts[int(teaser.get("part", len(parts) - 1))]
        if float(teaser.get("at", 0)) + teaser_s > tp["end"] - tp["start"]:
            raise SystemExit("Teaser liegt außerhalb des gewählten Teils.")
    total = planned_seconds(parts, teaser_s, outro_s)
    if not MIN_SECONDS <= total <= MAX_SECONDS:
        raise SystemExit(f"Compilation wäre {total:.1f} s lang – nötig sind {MIN_SECONDS:.0f}–{MAX_SECONDS:.0f} s "
                         "(unter 1 Minute zählt nicht für Creator Rewards).")
    with tempfile.TemporaryDirectory(prefix="vo-compile-") as tmp:
        t = Path(tmp)
        files = []
        for i, p in enumerate(parts):
            e, dur = p["edit"], p["end"] - p["start"]
            render_split(p["dir"] / "_roh" / "source.mp4", t / f"raw{i}.mp4", start=p["start"],
                         duration=dur, facecam=p["facecam"],
                         game_x=e.get("game_x", p["entry"].get("game_x")), blur=e.get("blur", []),
                         headline=e["headline"],
                         words=load_words(p["dir"] / "_roh" / "words.json") if e.get("subtitles", True) else [],
                         punch=e.get("punch", []), outro_seconds=0, font=font, max_bitrate="3M",
                         layout=e.get("layout", "split"), hook=e.get("hook"), head_style=e.get("head_style", "dark"))
            n = len(parts) - i
            write_banner_ass(t / f"banner{i}.ass", dur, p.get("label", f"PLATZ {n}"), p.get("badge", f"#{n}"),
                             p.get("comment", ""), font, flash_out=bool(teaser_s) and i == 0)
            _run(["-i", f"raw{i}.mp4", "-vf", f"ass=banner{i}.ass,format=yuv420p", *_ENC, f"part{i}.mp4"], t)
            files.append(f"part{i}.mp4")
        if teaser_s:
            k = int(teaser.get("part", len(parts) - 1))
            write_title_ass(t / "title.ass", teaser_s, spec["title"], spec.get("subtitle", ""), font)
            _run(["-ss", str(float(teaser.get("at", 0))), "-t", str(teaser_s), "-i", f"raw{k}.mp4",
                  "-filter_complex",
                  "[0:v]boxblur=28:3,eq=brightness=-0.2:saturation=1.3,ass=title.ass,format=yuv420p[v]",
                  "-map", "[v]", "-map", "0:a", *_ENC, "teaser.mp4"], t)
            files.insert(0, "teaser.mp4")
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
