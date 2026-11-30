# Review Runde 1

Verdikt: PASS

Geprüft: `git diff main...HEAD` auf `feat/f3-long-captions` (HEAD `c57f89c`).
Ausgeführt: `uv run pytest` (26 passed), `uv run pytest e2e` (4 passed),
`uv run ruff check .`, `uv run ruff format --check .`, `uv run pyright` (0 errors).
Zusätzlich Verhalten direkt nachgemessen (Fit-Ergebnisse, gerenderte BBoxen,
400/415/422-Pfade, 3000 Zufallscaptions auf Textverlust).

## Spec

- **Schrift startet bei ~1/10 der Bildhöhe.** `initial_font_size` ist
  `max(14, h//10)` (`fitting.py:30-31`), der Fit beginnt dort (`fitting.py:90`).
  Test: `tests/test_fitting.py:29-31`.
- **Umbruch an Wortgrenzen auf ~90 % der Breite.** `max_line_width = int(0.9*w)`
  (`fitting.py:42-43`), Greedy-Wrap an Wörtern (`fitting.py:65-78`), Messung inkl.
  Strich (`fitting.py:55-57`). Der 150-Zeichen-Fall prüft die Zeilenbreite explizit
  (`tests/test_fitting.py:78-81`).
- **Schrumpfen, solange Block > ~1/4 der Höhe.** `max_block_height = int(0.25*h)`
  (`fitting.py:46-47`), Schleife von Start- zu Mindestgröße (`fitting.py:90-99`).
  Fixe Startgröße bleibt bei kurzem Text erhalten (`tests/test_fitting.py:89-92`),
  langer Text wird kleiner (`tests/test_fitting.py:76`).
- **Untergrenze `max(14, h//30)` und 422.** `minimum_font_size` (`fitting.py:34-35`),
  `CaptionTooLong` (`fitting.py:14-19`, `fitting.py:100`), Übersetzung auf
  `422 caption_too_long` (`app.py:69-77`). Der 60-Zeichen-Fall ist für Top **und**
  Bottom getestet (`tests/test_app.py:56-73`, `tests/test_rendering.py:64-73`).
- **Nie stillschweigend abschneiden, auch kein überbreites Einzelwort.**
  `wrap_caption` hält ein Einzelwort intakt (`fitting.py:66`, `tests/test_fitting.py:66-67`);
  `fit_caption` verwirft jede Zeile über dem Limit und schrumpft weiter
  (`fitting.py:95-96`); erst die Untergrenze wirft. Kein Crop-Pfad im Code.
  Eigene Messung: `"W"*30` auf 400×400 wird auf 16 px verkleinert und vollständig
  gezeichnet; `"W"*60` wirft. 3000 Zufallscaptions ergaben keinen Textverlust und
  keine Zeile über dem Limit.
- **Prüffall 150 Zeichen auf 400×400.** API liefert 200/JPEG (`tests/test_app.py:45-53`);
  der inhaltliche Invariant (exakt 150 Zeichen, Join der Zeilen == normalisierter
  Eingabetext, Block ≤ 25 %, Zeilen ≤ 90 %, tatsächlich verkleinert) steht in
  `tests/test_fitting.py:70-81`. Kombination deckt die DoD ab.
- **422 nur für Fit-Fehler.** Im App-Code wird 422 ausschließlich im
  `CaptionTooLong`-Zweig erzeugt (`app.py:69-77`). 400 (kein Text) und 415
  (kein/unlesbares JPEG) sind unverändert (`app.py:60-68`); manuell bestätigt:
  PNG und Müll-Bytes → 415, leerer Text → 400. Hinweis: FastAPIs
  Request-Validierung kann weiterhin 422 liefern (z. B. fehlendes `image`); das ist
  Altverhalten und nicht Teil dieses Tickets.
- **Seite zeigt die 422-Meldung sichtbar.** `index.html` zeigt `body.message` bereits
  generisch (`index.html:26`, `index.html:61-79`); kein HTML-Change nötig. Der neue
  Browser-Test prüft `role=alert` sichtbar und enthält „too long“/„top“
  (`e2e/test_meme_page.py:20-32`).
- **Top und Bottom unabhängig, kein Overlap.** Getrennte `fit_caption`-Aufrufe
  (`rendering.py:62-68`), Top-Band ab `h//10`, Bottom-Band endet bei `9h//10`,
  je ≤ `h//4` hoch → Lücke 35 %–65 %. Tests: `tests/test_rendering.py:39-45`,
  `tests/test_rendering.py:48-61`; visuell in `docs/process/f3/evidence/` bestätigt.
- **Kein stiller Textverlust über die API.** `app.py:58-59` strippt; leerer/Whitespace-
  Text allein → 400. Überbreites Wort → 422. Kein Pfad gefunden, auf dem eine
  nicht-leere Caption als 200 ohne ihren Text zurückkommt.
- **Alte Tests bewusst geändert.** Die alten `h//40`-Randannahmen
  (`top < 20`, `bottom > h-20`) sind auf die neuen 10 %/90 %-Bänder umgestellt
  (`tests/test_rendering.py:17-30`) und in `state.md:24` begründet. Das ist
  ticketkonform, nicht stilles Test-Anpassen.
- **README korrekt.** `README.md:13-14` beschreibt 422 `caption_too_long`, Umbruch
  auf 90 %, Startgröße 1/10, Untergrenze `max(14, h//30)` und unabhängige Fits.

Bekannte, dokumentierte Grenze: Bei sehr kleinen/flachen Bildern ist eine 14-px-Zeile
inkl. Strich höher als `h//4`; z. B. liefert „hi“ auf 400×80 422. Das ist die direkte
Folge der AC (Mindestschrift 14 px, Blocklimit 1/4) und in `state.md:27` offengelegt.
Kein Blocker, aber im PR-Text erwähnenswert.

## Standards

- ruff check/format und pyright strict sind grün; keine neuen Dependencies, kein
  Build-System, `limits.py` unangetastet.
- Der Fit ist sauber in `fitting.py` gekapselt (pure Funktionen, `FittedCaption` als
  Wertobjekt, Font-Injektion für Tests); `rendering.py` bleibt Zeichnen, `app.py`
  Übersetzung auf HTTP. Keine toten Pfade, keine Duplikation der Fit-Logik.
- Tests sind invariant formuliert: Grenzwerte und Textbestand statt Pixel-Momentaufnahmen;
  Pixel-/Band-Tests nutzen Toleranzen (`tests/test_rendering.py:21-22`, `:44-45`),
  passend zum JPEG-Rauschen-Hinweis.
- Scope: Produktänderungen nur in `app.py`, `fitting.py`, `rendering.py`, den drei
  Tests, `README.md` und der `AGENTS.md`-Tabelle. `docs/agents/*` und
  `docs/process/f3/*` sind F3-Prozessartefakte, keine fremden Produktänderungen.
- Einzige Testlücke: Der Zweig „Einzelwort ist bei Startgröße zu breit, passt aber
  verkleinert“ wird nicht direkt getestet (siehe Findings). Das Verhalten selbst ist
  korrekt.

## Findings

| Schwere | Datei:Zeile | Befund | Erwartung |
| ------- | ----------- | ------ | --------- |
| minor | tests/test_fitting.py:66-67, 84-86 | Getestet sind „Wrap hält Einzelwort intakt“ und „60-Zeichen-Wort → `CaptionTooLong`“. Der mittlere Zweig – ein Einzelwort, das bei Startgröße zu breit ist, aber bei kleinerer Größe passt – wird nicht direkt geprüft. Verhalten ist korrekt (z. B. `"W"*30` → 16 px), aber eine Regression, die Einzelwörter nur noch ablehnt statt zu schrumpfen, fiele nicht unmittelbar auf. | Test ergänzen: Einzelwort, das bei Startgröße über `max_line_width` liegt und bei kleinerer Größe passt → eine unveränderte Zeile, `font_size < initial_font_size`, Breite ≤ Limit. |
| minor | src/meme_generator/fitting.py:69-78, 98-99 | Eine nur aus Whitespace bestehende Caption normalisiert zu `""`, `wrap_caption` liefert `()`, und `fit_caption` gibt ein gültiges `FittedCaption` ohne Zeilen zurück. `render_caption` zeichnet dann still nichts. Über die API nicht erreichbar (`app.py:58-60` strippt und liefert 400), aber für direkte Aufrufer von `render_caption`/`fit_caption` ein stiller No-Op. | Verhalten explizit machen: entweder leere normalisierte Caption als No-Op dokumentieren und testen oder mit klarer Ausnahme ablehnen. |
| minor | src/meme_generator/fitting.py:60-62, 90-99 | `line_height` enthält `2*outline`; dadurch überschreitet die 14-px-Mindestzeile auf flachen Bildern `h//4`, und selbst „hi“ wird mit 422 abgelehnt (verifiziert: 400×80). Das ist AC-konform (Mindestgröße + Blocklimit) und in `state.md:27` dokumentiert, kann Nutzer aber überraschen. | Bewusst akzeptieren und im PR-Text nennen – oder eine einzelne Zeile vom Blocklimit ausnehmen, falls flache Bilder unterstützt werden sollen. Kein Merge-Blocker. |

## Nicht geprüft

- Visuelle Qualität jenseits der BBox-/Bandprüfungen (kein Screenshot-Vergleich,
  keine Lesbarkeitsbewertung); die Evidenzbilder unter `docs/process/f3/evidence/`
  wurden nur gesichtet, nicht automatisiert verglichen.
- Andere Clients als die gebündelte Seite (die 422-Anzeige ist nur dort getestet).
- Last-/Speicherverhalten bei sehr großen Bildern oder sehr vielen Fontgrößen
  (F9, nicht F3-Scope).
- Die untracked Dateien `docs/process/f3/pr-body.md`, `docs/process/f3/evidence/`,
  `docs/process/workflow/`, `.idea/` und `joshua-feld-workflow-v1.png` sind nicht
  Teil des committeten Diffs und wurden nicht als PR-Inhalt bewertet.
