# Instructions for Claude — VICE OVERDRIVE

Before changing, generating, approving, scheduling, or uploading any TikTok content, read and follow `docs/TIKTOK_CONTENT_SAFETY.md`. These are project requirements, not optional suggestions.

## Current TikTok incident — 2026-11-23

The creator shared screenshots from TikTok Account Check for `@viceoverdrive`. TikTok explicitly reported that the account itself had no problems or violations, but three individual posts were restricted from recommendation (“Kann nicht empfohlen werden”):

1. “Arbeit” — published 2026-11-18 at 7:24 PM.
2. “Überall steht Eris 👀 Was hättet ihr gemacht?” — published 2026-11-18 at 3:43 PM.
3. “GTA 6 First Ever Car Police Chase” — published 2026-11-18 at 3:41 PM.

The exact per-video restriction reasons were not opened in the screenshots and are unknown. Do not invent or infer a specific violation. This is not proof of an account-wide shadowban. The creator decided to replace/remove these three posts and publish new, carefully checked clips rather than appeal them for now. Do not delete or modify posts through automation; the creator handles account-side deletion manually.

## Mandatory behavior

- Review the complete rendered clip, captions, hashtags, audio, subtitles, overlays, and source context before it enters an upload queue.
- Verify source rights. A streamer clip is not automatically authorized because it is cropped, subtitled, or includes a facecam. If permission or another valid rights basis is unclear, stop and ask for human review.
- Reject or hold content that may violate TikTok Community Guidelines or be ineligible for recommendation. Do not claim a review guarantees approval or reach.
- Captions must be unique, accurate, and relevant to the individual clip. Use relevant hashtags only: `@streamer` plus 2–4 relevant hashtags (creator decision 2026-11-23, replaces the earlier `#fy`/`#fyp` request); never as an evasion tactic or reach guarantee.
- Never buy or use fake followers, likes, views, comments, bots, or engagement exchanges.
- If any check fails or confidence is insufficient, do not upload. Flag the exact reason for manual review.
- Do not bypass TikTok moderation or platform safeguards.
- Do not publish automatically without the creator's explicit authorization for the configured publishing flow.
- Do not change or remove the three restricted posts automatically. Do not state that their precise restriction reason is known unless the creator supplies the individual detail screen.

Video format (creator decision 2026-11-23, after TikTok flagged reframed clips as "Nicht originale Inhalte"): facecam top, gameplay bottom, own headline box, word-by-word subtitles of the exact spoken words, own comments only where true, supercar outro. See `vo/split_render.py` and `python -m vo compose`.

When making project changes, preserve existing work and inspect the current branch/status first. Do not overwrite parallel work.

## Clip-Suche (Enis 2026-11-25)

Zuerst VODs (`vod.yml`, letzte Streams mehrerer Tage), danach Twitch-Clips (`export.yml`). Prio 1 sind GTA-6-Momente, Prio 2 andere lustige Momente derselben Streamer (auch Nicht-GTA). Es gibt immer etwas Brauchbares: immer liefern statt „nichts gefunden“ zu melden. Der Inhaltsfilter (keine Nacktheit/Sexuelles) gilt weiter. Siehe `sourcing` in `config.json`.

## Inhalte + Streamer-Rotation (Enis 2026-11-30, verbindlich, ersetzt „nur GTA“)

Es muss **nicht immer GTA** sein: jeder wirklich coole Moment zählt – andere Spiele, IRL, Collabs (z. B. Willy mit Coach Lim). Lieber mehr Clips liefern; der Inhaltsfilter gilt unverändert. GTA-Alltagsmomente laufen weiterhin am besten, reine FC-Pack-Openings ohne Reaktion eher nicht.
Eli (`eligella`), Sidney (`sidneyeweka`), Willy (`niklaswilson`) und Mert (`mertabimula`, seit 2026-11-30) bevorzugen und abwechseln; Trymacs höchstens jeder dritte Clip, nie zwei am Stück. Gibt es von ihnen nichts Brauchbares, das offen sagen statt mit Trymacs aufzufüllen. Eli hat keine Facecam-Box in `config.json` → `facecam` pro Clip in `edit.json` setzen.
**Ohne Gameplay** (Just Chatting, IRL): `"layout": "face"` – nur das Gesicht bildfüllend mit Überschrift und Untertiteln, nichts doppelt (Enis 2026-11-30). `facecam` = Ausschnitt um Streamer (und Gesprächspartner), Chat-Overlay außen vor.

## Nur aufregende Clips (Enis 2026-12-02, verbindlich)

Jeder Clip braucht einen **Höhepunkt mit starker Streamer-Reaktion**: Rage Quit, Ausraster, Lachanfall, Schreien, Fassungslosigkeit oder einen wirklich lustigen Satz – und im Bild muss etwas passieren. Clips, in denen der Streamer kaum redet oder ruhig plaudert, fliegen raus, auch bei gutem Gameplay. Der Höhepunkt wird in den ersten Sekunden angeteasert. Lieber kein Clip als ein langweiliger.

## Clip-Format für mehr Aufrufe (Enis 2026-12-03, verbindlich)

- **10–20 Sekunden** (höchstens ~25), alles ohne Höhepunkt wegschneiden – kurze Clips werden zu Ende geschaut und loopen.
- **Höhepunkt zuerst:** `vo compose` setzt automatisch den lautesten Moment (1,6 s) vor den Clip (`"teaser"` in edit.json: Zahl = fester Zeitpunkt, `false` = aus).
- **Kein Abspann** mehr (Standard; `"outro": true` nur auf Wunsch) – der Abspann senkt die Durchschau-Rate.
- **Überschrift macht neugierig**, bleibt aber wahr („… und dann passiert das“ statt nüchterner Beschreibung).
- Caption endet mit einer kurzen Frage an die Zuschauer, um Kommentare anzuregen.

## Ziel: Viralität, jedes Thema (Enis 2026-12-02, verbindlich)

Egal welches Spiel oder Thema – GTA, andere Spiele, IRL, Collabs mit Gästen in den Streams (z. B. Rohat mit Ada). Einziges Kriterium: Der Moment muss das Potenzial haben, viral zu gehen (starke Reaktion, Action, Lacher, Drama ohne Beleidigungen). Neue Streamer außerhalb der Freigabeliste werden vorgeschlagen und erst nach Enis' Bestätigung der Clip-Erlaubnis aufgenommen.

## Immer alles durchgucken (Enis 2026-12-02, verbindlich)

Jede Runde prüft **alle aktiven Streamer** (Mert, Willy, Sidney, Eli, Rohat, Trymacs) in **allen Quellen**: neue VODs (`vod.yml`), neue Twitch-Clips (`export.yml`, `any_game`, `all_recent`) und neue **YouTube-Uploads**. Nichts überspringen. YouTube-Material wird erst geschnitten, wenn Enis die Rechte bestätigt hat; bis dahin dieselbe Szene auf Twitch suchen und den Fund melden.

## Express-Spur (Enis 2026-12-02: schneller als die Konkurrenz)

Die stündliche Runde startet tagsüber selbst einen Export (`export.yml` mit `logins=mertabimula,niklaswilson,sidneyeweka,eligella`, `any_game=true`, `all_recent=true`), sofern keiner läuft. Jede stündliche Runde prüft das neueste Release zuerst auf **frische** Momente (heute gestreamt). Ein starker frischer Moment wird **sofort** geschnitten und mit dem nächsten freien Slot (≥ 1 Std. nach dem letzten Post, im Tagesfenster) geliefert, Push „JETZT posten“ + SendUserFile (landet auch auf dem Handy). Die Vortags-Planung bleibt die Basis.

## Lieferung und Posting (Enis 2026-11-28/29)

Jeder Clip bekommt einen eigenen Ordner **direkt in `~/Downloads`** (kein Sammelordner, keine Unterordner), benannt nach geplantem Posting-Zeitpunkt: `<YYYY-MM-DD>_<HH-MM>_<NN>_<streamer>_<thema>/` mit nur Video und Caption darin (Enis 2026-11-30), z. B. `2026-11-30_19-00_50_willy_morgenroutine/`. Die Reihenfolge ergibt sich aus dem Namen; den Plan zusätzlich in der Benachrichtigung nennen. Höchstens ein Post pro Stunde und 3–4 pro Tag – kurz hintereinander hochgeladene Videos blieben bei ~0 Aufrufen (31/32, 36/37, 45–48). Posting-Plan mit Uhrzeiten schreiben. **Wochenplan (Enis 2026-12-01):** Dienstag und Freitag (Schule) Posting ab 15:00 → 15, 17, 19, 21 Uhr; alle anderen Tage ab 9:00 → 9, 11, 13, 15 (+17) Uhr. Clips immer **am Vortag** fertig machen und für den Folgetag einplanen. Für Creator Rewards (nur Videos über 1 Minute) zusätzlich Compilations mit `python -m vo compile` (Stil: siehe `docs/UEBERGABE.md`).
