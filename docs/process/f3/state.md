# F3-Prozesslog

Append-only. Jeder Agent haengt seinen Eintrag an, aendert keine frueheren Eintraege.

## 2026-11-30 — Orchestrator, Preflight

- Fork bestaetigt: `hc-joshuafeld/meme-generator-kata`, Parent `BoP-haeger/meme-generator-kata`.
- Einziges Prio-1-Issue: #3 (F3).
- `uv` installiert (fehlte auf PATH), `uv sync` erfolgreich.
- Playwright-Chromium installiert.
- Baseline: `uv run pytest` 7 passed; `uv run pytest e2e` 3 passed.
- Branch `feat/f3-long-captions` von `main` angelegt.
- Kontext-Pack und Rollen-Prompts angelegt.

Naechster Schritt: Implementer, Runde 1 (red -> green).

## 2026-11-30T12:12:57+01:00 — Implementer, Runde 1
Branch: feat/f3-long-captions
Geaendert: src/meme_generator/fitting.py, src/meme_generator/rendering.py, src/meme_generator/app.py, tests/test_fitting.py (neu), tests/test_rendering.py, tests/test_app.py, e2e/test_meme_page.py, docs/process/f3/state.md
Tests: `uv run pytest` 24 passed; `uv run pytest e2e` 4 passed; `uv run ruff check .` sauber; `uv run ruff format --check .` sauber; `uv run pyright` 0 errors.
Entscheidungen:
- Fit in `fitting.py`: Uppercase/Whitespace-Normalisierung vor dem Greedy-Wrap; Zeilenbreite inkl. Strichbreite (`ceil(getlength)+2*outline`), Zeilenhoehe `ascent+descent+2*outline`.
- Startgroesse `max(14,h//10)`, Untergrenze `max(14,h//30)`, Schrittweite 1 px. Blocklimit `h//4`, Zeilenlimit `int(0.9*w)`. Passt bei der Untergrenze weder Zeile noch Block, wirft `fit_caption` `CaptionTooLong`; `render_caption` ergaenzt `part` (top/bottom).
- Top startet bei `h//10`, Bottom endet bei `h - h//10` (10 %/90 %). Das ersetzt den alten `h//40`-Rand; damit ist der Abstand zwischen den unabhaengig gefitteten Bloecken auch bei 25 % Blockhoehe sicher. Die alten Rendering-Tests wurden deshalb von Rand-/Einzeilenannahmen auf die neuen 10 %/90 %-Baender umgestellt (Ticketvorgabe: h//40 -> h//10, Begruendung hier).
- API: `CaptionTooLong` -> 422 `caption_too_long`, Message nennt `top` bzw. `bottom`. Fehlendes Bild/Text bleibt 400/415; `MAX_TEXT_CHARS` bleibt unangetastet.
- Testbilder werden in Tests per Pillow erzeugt; keine neuen Binaerdateien.
Offen/Risiken: Zeilenhoehe ist eine Font-Metrik-Naeherung (ascent+descent+Strich); Pixel-Tests nutzen Toleranz. Sehr kleine Bilder (unter ca. 4 Zeilenhoehen) liefern fuer jede Caption 422, weil die Mindestschrift 14 px nicht unter das h//4-Blocklimit passt — direkte Folge der AC, nicht F3-Scope-Erweiterung.
Naechster Schritt: Review.

## 2026-11-30T12:15:38+01:00 — Implementer, Self-Check-Fix
Branch: feat/f3-long-captions
Geaendert: README.md, AGENTS.md, tests/test_fitting.py, tests/test_rendering.py, docs/process/f3/state.md
Tests: `uv run pytest` 26 passed; `uv run pytest e2e` 4 passed; `uv run ruff check .` sauber; `uv run ruff format --check .` sauber; `uv run pyright` 0 errors.
Entscheidungen:
- README beschreibt jetzt Wrap auf 90 %, Startgroesse 1/10, Shrink bis max(14,h//30), unabhaengige Top/Bottom-Fits und 422 `caption_too_long`; AGENTS-Tabelle nennt Wrap und Grenzwerte.
- Test fuer 150 Zeichen prueft zusaetzlich die exakte Laenge, dass tatsaechlich verkleinert wird und dass jede Zeile inkl. Strich im 90%-Limit liegt.
- Neuer Unit-Test belegt: kurze Top-Caption bleibt bei Startgroesse, lange Bottom-Caption wird kleiner. Rendering-Test prueft obere/untere Baender und die unveraenderte Mitte (kein Overlap).
Offen/Risiken: unveraendert gegenueber Runde 1; keine Produktionsaenderung in diesem Fix.
Naechster Schritt: Review.

## 2026-11-30T12:21:59+01:00 — Implementer, Review-Nachtrag (Minor 1)
Branch: feat/f3-long-captions
Geaendert: tests/test_fitting.py, docs/process/f3/state.md
Tests: `uv run pytest -q` 27 passed; `uv run ruff check .` sauber; `uv run ruff format --check .` sauber; `uv run pyright` 0 errors.
Entscheidungen:
- Direkter Test fuer den mittleren Fit-Zweig: `"W" * 30` ist bei Startgroesse zu breit, passt aber nach Verkleinern als eine unveraenderte Zeile. Keine Produktdatei geaendert.
Offen/Risiken: keine.
Naechster Schritt: Review/Merge durch Orchestrator.

## 2026-11-30T12:24:00+01:00 — Reviewer, Runde 1

Verdikt: PASS (0 Blocker, 3 Minor). Details: `docs/process/f3/review.md`.
Geprüft: `git diff main...HEAD` (HEAD `c57f89c`), alle fünf Checks grün,
zusätzlich 400/415/422-Pfade und 3000 Zufallscaptions ohne Textverlust.

Minor 1 (fehlender Regressionstest für „Einzelwort schrumpft“) wurde danach
mit `f7f4d1b` geschlossen (nur Test, keine Produktänderung).
Minor 2 (Whitespace-No-Op bei direktem `render_caption`) und Minor 3
(422 auf sehr flachen Bildern) sind bewusst akzeptiert und im PR-Text dokumentiert.

Naechster Schritt: Git-Workflow / menschliches Merge-Gate.

## 2026-11-30T12:26:00+01:00 — Git-Workflow

Branch: feat/f3-long-captions
PR: https://github.com/hc-joshuafeld/meme-generator-kata/pull/1
Push: erfolgreich nach origin
Checks: pytest 27 passed, e2e 4 passed, ruff/format/pyright grün.
Hinweis: Review deckt `c57f89c`; danach kamen nur `f7f4d1b` (Test) und
`507fbb5` (Prozess-Evidenz/Bild), keine Produktänderung.
Offen: menschliches Merge-Gate.
