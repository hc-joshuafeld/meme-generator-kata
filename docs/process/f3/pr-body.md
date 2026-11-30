# F3: Lange Captions einpassen

Setzt https://github.com/BoP-haeger/meme-generator-kata/issues/3 um.

## Akzeptanzkriterien

- [x] Schrift startet bei etwa 1/10 der Bildhöhe.
- [x] Umbruch an Wortgrenzen bei etwa 90 % der Bildbreite.
- [x] Block höher als etwa 1/4 der Bildhöhe → Schrift wird kleiner.
- [x] Untergrenze etwa 1/30 der Bildhöhe, mindestens 14 px; sonst 422 und sichtbare Meldung.
- [x] Kein stilles Abschneiden, auch nicht bei einem einzelnen überbreiten Wort.

## Umsetzung

- Top und Bottom werden getrennt gefittet und getrennt gezeichnet.
- Greedy-Wrap an Leerzeichen; gültig ist ein Fit, wenn die breiteste Zeile ≤ 90 % der
  Bildbreite und der Block ≤ 25 % der Bildhöhe ist.
- Schriftgröße läuft von `h//10` bis `max(14, h//30)` in 1-px-Schritten.
- Passt ein Block auch bei der Untergrenze nicht, antwortet die API mit
  `422 {"error": "caption_too_long", "message": ...}`. Die Seite zeigt `message` an.
- Ein einzelnes Wort, das breiter als eine Zeile ist, wird mitverkleinert; erst wenn es
  bei der Untergrenze nicht passt, gibt es 422. Es wird nie geclippt.
- Top beginnt bei `h//10`, Bottom endet bei `h - h//10`; die alten `h//40`-Tests wurden
  bewusst auf die neuen Bänder umgestellt.

## Nachweise

- Unit: `uv run pytest` → 27 passed
- E2E: `uv run pytest e2e` → 4 passed
- Lint/Typen: `uv run ruff check .`, `uv run ruff format --check .`, `uv run pyright` → grün
- Prüffall 150 Zeichen auf 400 × 400 px: API 200/JPEG; BBox `(21, 44, 379, 116)`,
  also innerhalb 90 % Breite und ≤ 25 % Blockhöhe. Evidenz:
  `docs/process/f3/evidence/150-chars-top-400x400.jpg`
- Prüffall 60-Zeichen-Einzelwort auf 400 × 400 px: API 422
  `{"error": "caption_too_long", "message": "The top caption is too long ..."}`.
  Evidenz: `docs/process/f3/evidence/60-char-word-422.json`
- Top/Bottom unabhängig: `docs/process/f3/evidence/short-top-long-bottom-400x400.jpg`
- Review: `docs/process/f3/review.md` — Verdikt PASS (0 Blocker, 3 Minor).

## Bewusste Grenzen

- Sehr flache Bilder (z. B. 400 × 80) liefern für jede Caption 422, weil eine 14-px-Zeile
  inkl. Strich höher als `h//4` ist. Das folgt direkt aus „Mindestschrift 14 px“ plus
  „Block ≤ 1/4 der Höhe“ und ist in `state.md` dokumentiert.
- Eine nur aus Whitespace bestehende Caption ist über die API nicht erreichbar (dort
  wird gestrippt und 400 geliefert). Direkte Aufrufer von `render_caption` zeichnen
  dafür nichts; kein API-Pfad betroffen.
- Kein Eingabe-Längenlimit in F3; `MAX_TEXT_CHARS` bleibt unangetastet.

## Prozess

- Rollen und Kontext: `docs/agents/`, `docs/process/f3/`
- Review: `docs/process/f3/review.md`
- Prozesslog: `docs/process/f3/state.md`
- Workflow-Bild: `joshua-feld-workflow-v1.png`

Merge erst nach menschlichem Review.
