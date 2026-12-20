# Lab 14 — AI-assisted QA

This local project contains the five Lab 14 exercises. The attached handout
and starter archive are intentionally not part of the repository. No GitHub
remote was configured and nothing was published.

## Run on Windows

```powershell
$python = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"
& $python -m venv .venv
$venvPython = ".\.venv\Scripts\python.exe"
& $venvPython -m pip install pytest
& $venvPython -m pytest -v

npm ci
npx playwright install chromium
$env:DEMO = "demo-v1.html"
npm test -- --project=chromium

node generate_users.js
& $venvPython check_data.py users.csv
& $venvPython check_data.py users-bad.csv  # expected to report six seeded issues
& $venvPython check_staff.py staff.csv units.csv
```

`package-lock.json` was generated from the pinned `package.json` dependency so
`npm ci` works reproducibly. Replace the Python executable path if Python 3.12
is installed elsewhere. The virtual environment is ignored by Git.

## Task 1–2: validator specification and implementation

`TEST_CASES.md` records 15 reviewed cases (10 email, 5 password), their
requirement mapping, the exclusions, and the AI-capture limitations. The
specification-first pytest run was committed before the implementation fix:

| Version | Result | Evidence |
|---|---:|---|
| Starter validators | 11 passed, 4 failed | `results/validators-before.txt` |
| Fixed validators | 15 passed | `results/validators-after.txt` |

The four initial failures showed that the starter accepted an empty local
part, multiple `@` signs, a domain without a dot, and case variants of the
blocked `test.com` domain. Password behavior already met the specification.
The change is limited to `is_valid_email`; the tests/results commit precedes
the separate `validators.py`-only fix commit.

The code comparison is the original starter implementation versus the
AI-authored specification-based fix, evaluated by the same cases. This session
did not have a separate, blind second-assistant/code-only run or expose a
model identifier; no independent model output is claimed.

## Task 3: Playwright locator comparison

`tests_pw/login.spec.ts` exercises the original ID locator, a stable
form-submit CSS candidate, and the accessible button role/name on both demo
versions. Complete command output is in `results/`.

| Locator strategy | demo-v1 | demo-v2 | Observation |
|---|---:|---:|---|
| `#loginBtn` | Pass | Expected failure | The v2 redesign removed that ID; the captured failure is a 10-second locator timeout. |
| `form button[type="submit"]` | Pass | Pass | Candidate repair survives the markup change. |
| `getByRole('button', { name: 'Нэвтрэх' })` | Pass | Pass | Semantic locator survives and expresses the user-visible control. |

The “AI-healed” label identifies a candidate written in this Copilot session,
not the result of a separate model call. The role locator is the preferred
long-term test because it asserts the accessible control rather than a CSS
implementation detail.

## Task 4: fictional users

`generate_users.js` deterministically creates 20 fictional records in
`users.csv` and a separate `users-bad.csv` with six seeded defects. The
Python checker uses explicitly documented local rules: required fields,
unique `U###` IDs and emails, one dotted email address, integer ages from 18
through 80, and 10-digit phones. The clean file returned 0 findings; the bad
file returned exactly six: duplicate ID, malformed email, missing name,
out-of-range age, duplicate email, and malformed phone. Outputs:
`results/users-clean.txt` and `results/users-bad.txt`.

Writing `check_data.py` in a non-AI-first workflow was not feasible inside
this AI coding session. The checker and generator are therefore not
represented as independent human-authored work.

## Task 5: staff data quality

`check_staff.py` implements the six dictionary-based measures and singleton
k-anonymity check. Detailed rule decisions, results, edge-case tests, and
limitations are in [DQ_REPORT.md](DQ_REPORT.md); raw output is
`results/staff-audit.txt`.

The final Python run reports **40 passed**. Playwright's package installation
was verified with `npm ci`; all six locator scenarios were run in Chromium.
The expected v2 legacy-locator failure is preserved as evidence, not treated
as an environment failure.

## Private submission step

If the instructor requires identifying details, add your own name/student
code privately at submission time. No identity or student code is stored in
this project, and this repository has not been published.
