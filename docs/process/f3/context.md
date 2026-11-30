# F3-Kontext: Repo-Kompass

## Ziel

F3 umsetzen: Captions wraps und schrumpfen, Top/Bottom unabhängig, bei Nicht-Passen
422 statt abgeschnittener Schrift. Nur F3, keine Nebenreparaturen.

## Einstiegspunkte

| Pfad | Rolle |
| ---- | ----- |
| `src/meme_generator/app.py` | FastAPI, `POST /memes`, Fehlerformat, 422-Pfad |
| `src/meme_generator/rendering.py` | zeichnet die Caption |
| `src/meme_generator/fitting.py` | Schriftgröße und Randbreite |
| `src/meme_generator/index.html` | Seite; zeigt `message` aus JSON-Fehlern |
| `assets/fonts/Anton-Regular.ttf` | Font, wird beim Start geladen |
| `tests/` | schnelle Unit-Tests ohne Server/Browser |
| `e2e/` | echter Server, HTTP + Browser (Playwright) |

## Ist-Verhalten

- `initial_font_size(h) = max(14, h // 10)`.
- `render_caption` zeichnet **eine** Zeile pro Caption, `anchor="ma"` bzw. `"md"`,
  Rand `max(4, h // 40)`, kein Umbruch, kein Shrink.
- `app.py` liest das Bild, prüft JPEG, ruft `render_caption` und gibt JPEG zurück.
- Fehler: `{"error": "...", "message": "..."}`; die Seite zeigt `message` an.
- `MAX_TEXT_CHARS` existiert, wird aber nicht erzwungen. Das ist nicht F3.

## Fallen

1. **Alte Tests kodieren altes Verhalten.** `tests/test_rendering.py` erwartet
   `top < 20` und `bottom > h - 20` bei 400×300. Mit `h//10` sind das ca. 30 px.
   Diese Tests werden bewusst und begründet angepasst; sie sind Teil des Tickets.
2. **Pillow 13.** Textmetriken mit `font.getlength(...)` bzw.
   `draw.textbbox(..., stroke_width=...)` messen. Strichbreite gehört in die Messung,
   sonst ragt der Rand heraus. `stroke_width` skaliert mit der Schriftgröße.
3. **JPEG-Rauschen.** Pixelvergleiche brauchen Toleranz; die bestehenden E2E-Tests
   nutzen dafür `JPEG_NOISE = 30`. Keine exakten Pixelwerte behaupten.
4. **Großbuchstaben.** Vor dem Umbruch uppercasen, damit Messung und Rendering
   dieselbe Zeichenfolge sehen.
5. **Einzelwort.** Greedy-Wrap kann ein Wort nicht brechen. Dann muss die Schrift
   kleiner werden; bei der Untergrenze ist 422 korrekt. Niemals croppen.
6. **Top/Bottom unabhängig.** Nicht die gemeinsame Schriftgröße aus beiden Texten
   ableiten. Jeder Block bekommt seinen eigenen Fit.
7. **Overlap.** Maximal 25 % Höhe pro Block, Top beginnt bei 10 %, Bottom endet bei
   90 %. Damit ist genug Abstand; trotzdem im Test prüfen.
8. **Font-Cache.** `_font` ist `@cache`; neue Größen sind billig, aber nicht pro Request
   unendlich viele Varianten einführen. Schrittweite 1 px ist bei ≤ 400 px ok.

## Befehle

```sh
uv run pytest
uv run pytest e2e
uv run ruff check .
uv run ruff format --check .
uv run pyright
```

Server manuell: `uv run python -m meme_generator`, dann <http://127.0.0.1:8000>.

## Nicht-Scope

- F1 (Regeln/Meldungen), F5 (einheitliche Fehler), F8 (Grenzen/Überlast),
  F4 (PNG/WebP), F6 (Uploads), F7 (Logs), F9 (Leistung), F10 (Animation).
- Keine Änderung an `limits.py`, keine neuen Dependencies, kein Build-System.
- Kein Refactor der App-Struktur, keine neuen Endpunkte.

## Definition of Done

- AC aus `issue.md` sind getestet und erfüllt.
- 150 Zeichen auf 400×400 → 200 mit vollständigem Text und Block ≤ 25 % Höhe.
- 60-Zeichen-Einzelwort auf 400×400 → 422; die Seite zeigt die Meldung.
- Alle fünf Prüfkommandos grün.
- `state.md` aktualisiert.
