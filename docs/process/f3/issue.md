# F3: Lange Captions

Quelle: https://github.com/BoP-haeger/meme-generator-kata/issues/3

## Was

Top text und Bottom text werden unabhängig voneinander eingepasst.

Heute läuft ein langer Text in einer Zeile über den Bildrand hinaus.

## Akzeptanzkriterien

- [ ] Die Schrift startet bei etwa 1/10 der Bildhöhe.
- [ ] Der Text bricht an Wortgrenzen auf etwa 90 % der Bildbreite um.
- [ ] Solange der Textblock höher ist als etwa 1/4 des Bilds, wird die Schrift kleiner.
- [ ] Untergrenze ist etwa 1/30 der Bildhöhe, mindestens 14 px. Passt der Text dann noch
      nicht, antwortet die API mit 422 und die Seite zeigt die Meldung.
- [ ] Text wird nie stillschweigend abgeschnitten, auch kein einzelnes Wort, das breiter
      ist als eine Zeile.

## Prüffälle

- [ ] 150 Zeichen auf einem Bild mit 400 × 400 px
- [ ] ein einzelnes Wort mit 60 Zeichen

## Auslegung für die Umsetzung

- „Etwa“ heißt: exakte Zielwerte `h//10`, `int(0.9*w)`, `h//4`, `max(14, h//30)`;
  Tests prüfen mit kleiner Toleranz, nicht auf exakte Pixel.
- Ein Wort, das breiter als eine Zeile ist, darf nicht abgeschnitten werden. Es wird
  mitverkleinert; passt es auch bei der Untergrenze nicht, gibt es 422.
- Top und Bottom werden getrennt gefittet und getrennt gezeichnet.
- 422 nur für „Eingabe ist gültig, passt aber nicht“. Fehlendes Bild/Text bleibt
  400/415 wie bisher.
- Kein Eingabe-Längenlimit in F3. `MAX_TEXT_CHARS` wird hier nicht erzwungen.
