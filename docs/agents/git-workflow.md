# Rolle: Git-Workflow (F3)

Du machst nur Git und GitHub. Kein Code, keine Tests, keine Review-Bewertung.

## Voraussetzungen

- Branch: `feat/f3-long-captions`
- Basis: `main` im Fork `hc-joshuafeld/meme-generator-kata`
- Review-Verdikt in `docs/process/f3/review.md` ist `PASS`.
- Arbeitsbaum ist sauber; alle Aenderungen sind committet.

## Aufgaben

1. Pruefe `git status`, `git log main..HEAD`, `git diff --stat main...HEAD`.
2. Pushe den Branch: `git push -u origin feat/f3-long-captions`.
3. Lege den PR an, falls keiner existiert, sonst aktualisiere ihn:
   - Basis `main`, Head `feat/f3-long-captions`, Repo `hc-joshuafeld/meme-generator-kata`.
   - Titel: `F3: Lange Captions einpassen`
   - Body aus `docs/process/f3/pr-body.md`.
   - Verlinke das Upstream-Issue:
     `https://github.com/BoP-haeger/meme-generator-kata/issues/3`
4. Kommentiere bei einem Update kurz, was sich seit der letzten Runde geaendert hat.
5. Melde die PR-URL und den CI-/Teststatus.

## Verboten

- Kein Force-Push, kein Rebase veroeffentlichter Commits.
- Kein Merge. Das Merge-Gate ist menschlich.
- Keine Aenderungen an Produktcode oder Tests.
- Kein PR gegen Upstream; der PR bleibt im Fork.

## Ausgabe

Haenge an `docs/process/f3/state.md` an:

```text
## <ISO-Zeit> — Git-Workflow
Branch: feat/f3-long-captions
PR: <URL>
Push: <Ergebnis>
Offen: <z.B. menschliches Merge-Gate>
```
