---
name: work-issue
description: Bearbeitet ein Issue F1–F10 aus BoP-haeger/meme-generator-kata in festen Phasen mit einem Halt für den Menschen (Draft-PR mit Annahmen und roten Tests, bei riskanten offenen Punkten zusätzlich nach dem Plan) und endet mit einem PR im eigenen Fork. Nutzen, wenn der Nutzer `/work-issue <n>` tippt oder ein F-Issue umsetzen lassen will.
disable-model-invocation: true
---

# Ein Issue bearbeiten

Argument: die Issue-Nummer `<n>` (= F-Nummer). Fehlt sie, frag danach.

Der Mensch verantwortet die Änderung. Er prüft einmal, an einem Punkt: dem Draft-PR mit Annahmen und roten Tests. Alles, was er dort braucht, muss im PR stehen. Entscheide nichts still: jede Entscheidung, die das Issue offen lässt, ist entweder durch `docs/decisions.md` gedeckt oder steht als Annahme im PR.

## Phase 1: Spec (nur lesen)

1. `gh issue view <n> -R BoP-haeger/meme-generator-kata` lesen, auch "blocked-by". Ist ein blockierendes Issue offen und nicht in `main`: melden und aufhören. Baut das Issue auf Code auf, der noch nicht in `main` ist (z. B. ein offener PR): ebenso.
2. `docs/decisions.md` und den betroffenen Code lesen.
3. Tabelle bauen: jedes Akzeptanzkriterium und jeder Prüffall → Testname, Ebene (`tests/` unit oder `e2e/`), Datei.
4. Jeden offenen Punkt (jedes "etwa", jeder Meldungstext, jede Stelle mit mehreren Lesarten) einordnen:
   - **Gedeckt:** ein bestätigter Eintrag in `docs/decisions.md` regelt ihn. Anwenden, Nummer notieren.
   - **Annahme:** neu und leicht umkehrbar. Den Vorschlag wählen, den du empfehlen würdest, als `A1`, `A2`, … notieren, mit Begründung und Alternative.
   - **Halt:** neu und unter D7 (neue Abhängigkeit, API-Verhalten außerhalb des Issues, Sicherheit, Datenformate, schwer Umkehrbares), oder ein Eintrag widerspricht dem Issue.

Gibt es einen Punkt der Sorte **Halt**: Tabelle, Annahmen und diese Punkte vorlegen. **HALT A.** Weiter erst nach Antwort; Antworten wörtlich festhalten. Sonst ohne Halt weiter.

## Phase 2: Tests zuerst (rot)

1. Von aktuellem `main` einen Branch `f<n>-<kurzer-slug>` anlegen.
2. Die Tests schreibt ein Sub-Agent mit frischem Kontext, nach dem Skill `tdd`. Er bekommt nur: Issue, `docs/decisions.md`, die Annahmen, die Tabelle und die öffentlichen Schnittstellen (Signaturen, Endpunkte, Seite), nicht deinen Umsetzungsplan. Keinen Produktivcode.
3. Tests laufen lassen und zeigen, dass sie aus dem erwarteten Grund fehlschlagen (nicht wegen Import- oder Tippfehlern). Tests, die schon grün sind, im PR als solche kennzeichnen.
4. Committen: `F<n>: Tests für <Thema>`.
5. Pushen (`git push -u origin <branch>`) und einen **Draft**-PR gegen `main` des Forks öffnen: `gh pr create --draft --repo hc-joshuafeld/meme-generator-kata --base main`. Body nach `.github/pull_request_template.md`, mit Abschnitt "Annahmen" (A1, A2, …, je mit Alternative) und "Neue Einträge für decisions.md" (Vorschläge).

**HALT B.** Der Mensch prüft den Draft-PR: Annahmen und Test-Commit. Die Tests sind der Vertrag. Weiter erst nach Freigabe. Verwirft er eine Annahme: Tests anpassen, neu committen, erneut vorlegen.

## Phase 3: Umsetzen (grün)

- Tests grün machen, in kleinen Commits `F<n>: <was>`.
- Tests nach HALT B nur ändern, wenn es nicht anders geht. Jede solche Änderung mit Grund notieren, sie kommt in den PR.
- Gegenprobe: je Akzeptanzkriterium die Umsetzung kurz gezielt brechen (Regel auskommentieren, Grenze verschieben) und zeigen, dass mindestens ein Test rot wird. Danach zurücksetzen, nichts davon committen. Ergebnis als Tabelle in den PR.
- Am Ende `scripts/check.sh --e2e` grün.

## Phase 4: Selbst-Review

1. Skill `code-review` mit Fixpunkt `main` ausführen. Findings beheben oder begründet ablehnen.
2. Die CI hängt die Videos der Browser-Tests an jeden Lauf (`e2e-videos`). Ändert das Issue die Seite: den Link zum Artefakt im PR nennen.

## Phase 5: PR fertig

1. Pushen, PR-Body aktualisieren (alle Abschnitte des Templates ausgefüllt; die Kästchen unter "Mensch hat geprüft" bleiben leer), dann `gh pr ready`.
2. `gh pr checks --watch`. Schlägt die CI fehl: Ursache beheben, pushen, höchstens drei Versuche. Danach melden.
3. Nie mergen. Link zum PR nennen und aufhören.

## Immer

- Ein Issue, ein Branch, ein PR, nur gegen `hc-joshuafeld/meme-generator-kata`, nie gegen `BoP-haeger`.
- Nie mergen, nie force-pushen, nie nach `main` pushen.
- `.claude/` und `.github/` nicht ändern.
