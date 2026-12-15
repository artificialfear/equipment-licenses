# Equipment Licenses: handoff notes

Raven Band students study care rules and pass a test to earn a license for each area of the band room (L-00 Band Room
Basics and L-01 Band Room Procedures first, then percussion P-01 to P-04 and W-01 school-owned winds). Mat Graham's
project; students take it on school iPads/Chromebooks. Static site on GitHub Pages (main / root), no build step.

## Files
- `index.html`: the whole app (HTML, CSS, JS in one file). Views: Student (home → study → test → result → certificate)
  and Director (verify a code). Nothing is sent anywhere; progress is in the device's localStorage.
- `tools/licenses.py`: turns the question banks into a readable `licenses.json` and back (see below).
- `README.md`: what the licenses are, for people.

## How it works
- `LICENSES` (one line in index.html) = the 7 licenses as base64 JSON, so the answer key isn't readable with View
  Source. Each license: `id, tag, name, blurb, lead, sections` (study pages), `practical` (hands-on check-off),
  `bank` (questions). A question = `{ q, opts, why, crit }`: **the first option is the right answer** (buildTest
  shuffles them); `crit: true` = must be answered correctly and is always on the test.
- Test = every critical question + random others up to the license's count (`qCount`). Pass = `PASS_PCT` (80%) overall
  AND every critical question right. Retake button reshuffles.
- Certificate shows a verification code: `makeCode(name, license, date)` = two FNV hashes with `SALT`. The Director tab
  re-computes it from the name, license and date on the student's screenshot. **Changing `SALT` invalidates every code
  already issued.** A license only counts after Mat initials the hands-on check-off (on paper).

## Editing questions
1. `python3 tools/licenses.py decode` → `licenses.json` (readable).
2. Edit it (keep the right answer FIRST in `opts`).
3. `python3 tools/licenses.py encode` → updates index.html. Commit index.html only.
`licenses.json` is in `.gitignore` on purpose: the repo is public, so committing it would publish the answer key.
(Decode + encode with no edits gives back the identical file: checked 12/13/2026.)

## Conventions
- Student-facing words: plain, encouraging, ages 11–14; "Mr. Graham".
- No student data leaves the device; no logins.
- Deploy = push to main (Pages rebuilds in about a minute).

## Tests
`python3 tests/smoke.py` (Playwright): question banks (one right answer, every critical question on the test), pass/fail rules, certificates for
accented and non-Latin names, the Director check, saving turned off, phone width. It never prints answers.

## Names and codes (12/15/2026)
`norm()` strips accents and keeps every alphabet; `oldNorm()` is the earlier rule, still accepted by the Director check so codes
already issued stay valid. The name is taken when the test starts (`current.who`).
