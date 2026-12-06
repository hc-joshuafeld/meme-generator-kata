---
name: work-issue
description: Bearbeitet ein Issue F1–F10 aus BoP-haeger/meme-generator-kata in festen Phasen mit zwei Halten für den Menschen (Plan, Tests) und endet mit einem PR im eigenen Fork. Nutzen, wenn der Nutzer `/work-issue <n>` tippt oder ein F-Issue umsetzen lassen will.
disable-model-invocation: true
---

# Ein Issue bearbeiten

Argument: die Issue-Nummer `<n>` (= F-Nummer). Fehlt sie, frag danach.

Der Mensch verantwortet die Änderung. Deine Aufgabe ist, ihm jede Entscheidung vorzulegen und Belege zu liefern, die er prüfen kann. Entscheide nichts still, was das Issue offen lässt.

## Phase 1: Spec (nur lesen)

1. `gh issue view <n> -R BoP-haeger/meme-generator-kata` lesen, auch "blocked-by". Ist ein blockierendes Issue offen und nicht in `main`: melden und aufhören.
2. Den betroffenen Code lesen.
3. Dem Menschen vorlegen:
   - Tabelle: jedes Akzeptanzkriterium und jeder Prüffall → Testname, Ebene (`tests/` unit oder `e2e/`), Datei.
   - Dateien, die du ändern willst.
   - Offene Fragen: jedes "etwa", jeder Meldungstext, jede Stelle, an der das Issue mehrere Lesarten zulässt. Mit deinem Vorschlag je Frage.

**HALT 1.** Warte, bis der Mensch die Fragen beantwortet und den Plan freigegeben hat. Halte seine Entscheidungen wörtlich fest, sie kommen in den PR.

## Phase 2: Tests zuerst (rot)

1. Von aktuellem `main` einen Branch `f<n>-<kurzer-slug>` anlegen.
2. Nur Tests schreiben, nach dem Skill `tdd`. Keinen Produktivcode.
3. Tests laufen lassen und zeigen, dass sie aus dem erwarteten Grund fehlschlagen (nicht wegen Import- oder Tippfehlern).
4. Committen: `F<n>: Tests für <Thema>`. SHA nennen.

**HALT 2.** Der Mensch prüft den Test-Commit (`git show <sha>`). Die Tests sind der Vertrag. Weiter erst nach Freigabe.

## Phase 3: Umsetzen (grün)

- Tests grün machen, in kleinen Commits `F<n>: <was>`.
- Tests nach HALT 2 nur ändern, wenn es nicht anders geht. Jede solche Änderung mit Grund notieren, sie kommt in den PR.
- Am Ende `scripts/check.sh --e2e` grün.

## Phase 4: Selbst-Review

1. Skill `code-review` mit Fixpunkt `main` ausführen. Findings beheben oder begründet ablehnen.
2. Ändert das Issue die Seite: Video aufnehmen mit `uv run pytest e2e --video on --output videos --slowmo 500` und den Pfad nennen.

## Phase 5: PR

1. Branch in den eigenen Fork pushen: `git push -u origin <branch>` (der Mensch bestätigt).
2. PR gegen `main` des Forks öffnen, nie gegen `BoP-haeger`: `gh pr create --repo hc-joshuafeld/meme-generator-kata --base main`. Body nach `.github/pull_request_template.md` (Skill `pr` für den Text), alle Abschnitte ausgefüllt. Die Kästchen unter "Mensch hat geprüft" bleiben leer.
3. Nie mergen. Link zum PR nennen und aufhören.
