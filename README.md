# Lab 14 — AI-assisted QA

**Student identity:** Intentionally omitted from this public repository for
privacy; provide your own name and student code privately in the course
submission.

## Environment recorded for this audit

These are the actual Windows-environment version outputs:

```text
.\.venv\Scripts\python.exe --version
Python 3.12.10

.\.venv\Scripts\pytest.exe --version
pytest 9.2.0

node -v
v24.19.0

npx playwright --version
Version 1.62.1
```

The virtual environment is ignored by Git. Run from PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install pytest
.\.venv\Scripts\python.exe -m pytest -v
npm ci
npx playwright install chromium
npm test
```

The handout targets Ubuntu; these commands are the tested Windows equivalents.
Do not commit `.venv/`, `node_modules/`, `test-results/`, or
`playwright-report/`.

## Task 1 — Requirements to login test cases

`test-cases.md` contains 10 reviewed cases mapped only to login requirements
R1–R5. The assistant suggested 15 candidates: 10 were retained, two redundant
candidates were removed, and three unspecified behaviors were moved to
clarification questions. In particular, lock duration, behavior during an
active lock, whitespace-only email, and unknown-account behavior are not
silently treated as requirements. The prompt, complete candidate list, and
review are in `prompts/ajil1.md`. These are test designs; this repository
does not contain a login app that implements R1–R5.

## Task 2 — Specification-first validator tests

The prompt and candidate pytest code are captured in `prompts/ajil2.md`.
`results/pytest-ai-before.txt` records the original 15-case run before the
validator fix (11 passed, four failed); `results/pytest-ai-after.txt` records
the 15-case post-fix run (15 passed). Each original failure was judged a code
defect:

| Failing input | What failed | Decision and reason |
|---|---|---|
| `@example.com` | Empty local part was accepted. | Code defect: the docstring requires a non-empty local part. |
| `user@@example.com` | More than one `@` was accepted. | Code defect: the docstring requires exactly one `@`. |
| `user@example` | A domain without a dot was accepted. | Code defect: the docstring requires a dot after `@`. |
| `user@TEST.COM` | Case variant of the blocked domain was accepted. | Code defect under the documented choice to block exact `test.com` case-insensitively. |

During this audit, `a@.com` was added as a boundary case and interpreted as
invalid because a domain label cannot be empty. It failed against the earlier
implementation (`results/pytest-ai-boundary-before.txt`) and passes after the
separate implementation-only commit (`results/pytest-ai-boundary-after.txt`).
The original specification does not define full RFC email validation;
`test.com.evil` and `sub.test.com` remain valid because neither is the exact
blocked domain. The test addition and its fix are separate commits, and the
earlier test-first/fix commits remain in history.

The requested blind code-only comparison was not performed. The assistant had
already seen the specification, so no result is claimed and no
`pytest-ai-code-only.txt` was fabricated. The current prompt capture is not
retroactive evidence of that blind run.

## Task 3 — Playwright locator comparison

`tests_pw/login.spec.ts` runs the legacy ID locator, a CSS self-healing
candidate, and a semantic role locator against the local demo HTML files.
The complete outputs are under `results/`:

| Strategy | v1 | v2 | Evidence |
|---|---|---|---|
| `#loginBtn` | Pass | Expected `TimeoutError` waiting for the removed locator (10-second timeout). | `pw-v1.txt`, `pw-v2-broken.txt` |
| `form button[type="submit"]` | Pass | Pass | `pw-v1-healed.txt`, `pw-v2-healed.txt` |
| `getByRole('button', { name: 'Нэвтрэх' })` | Pass | Pass | `pw-semantic-v1.txt`, `pw-semantic-v2.txt` |

The CSS locator is a candidate based on the retained form and submit type; it
can still break if that structure changes. The semantic locator describes the
accessible, user-visible button and is preferred for the long-term test.
All three v1 strategies also pass together in the fresh-clone run recorded in
`results/pw-v1-all.txt`.
`prompts/ajil3.md` records the locator recommendation and review. The captured
prompt was generated during this audit; it does not claim that the original
CSS candidate came from a separate historical model call.

## Task 4 — Synthetic users and checker

`prompts/ajil4.md` contains the prompt and the exact 20-row synthetic CSV
output saved as `users.csv`. It uses reserved `example.test` email addresses
and contains no personal data. The first run is clean
(`results/check-v1.txt`), so no regeneration was needed. `check_data.py`
checks the exact five-column schema, 20-row count, required values, unique
well-formed email addresses, and integer ages strictly between 0 and 120.
`users-bad.csv` is a separate negative fixture: it seeds a row-count
mismatch, duplicate email, malformed email, missing role, and out-of-range
age; all five appear in `results/check-bad.txt`. Focused tests are in
`tests_ai/test_check_data.py`.

## Task 5 — Staff data quality

`staff.csv`, `units.csv`, and `DATA_DICTIONARY.md` remain byte-for-byte
unchanged. The profile is recorded in `results/profile-staff.txt`; the
checker output and six-measure summary are in `results/check_staff.txt`.
Rule codes are embedded in each finding and map to the dictionary as follows
(line numbers include the CSV header):

| Code | Dictionary row / rule | Measure | Findings | Data-file lines |
|---|---|---|---:|---|
| U1 | Duplicate policy: later exact full-row duplicate | Uniqueness | 6 | 104, 165, 227, 242, 275, 292 |
| U2 | `staff_id`: one ID per person | Uniqueness | 4 | 117, 144, 238, 241 |
| C1 | Required fields and placeholder agreement | Completeness | 8 | 29, 56, 66, 69, 105, 141, 143, 160 |
| V1 | `staff_id`: `S` plus five digits | Validity | 0 | — |
| V2 | `email`: exactly one dotted address | Validity | 9 | 20, 72, 97, 113, 125, 151, 163, 243, 270 |
| V3 | `ext_phone`: optional four-digit value | Validity | 0 | — |
| V4 | `room`: optional 3 digits plus lowercase Cyrillic suffix | Validity | 3 | 91, 152, 219 |
| V5 | `hire_date`: valid ISO date | Validity | 3 | 58, 147, 295 |
| V6 | `hire_date`: not after as-of date | Validity | 2 | 46, 274 |
| V7 | `updated_at`: valid ISO date | Validity | 0 | — |
| C2 | `lastname`, `firstname`: Cyrillic/hyphen spelling and spacing | Consistency | 13 | 14, 38, 55, 74, 99, 100, 102, 118, 172, 186, 218, 262, 288 |
| C3 | `job_title`: exact controlled list | Consistency | 0 | — |
| C4 | `education`: exact controlled list | Consistency | 5 | 76, 122, 130, 182, 225 |
| A1 | `unit_id`: exists in `units.csv` | Accuracy | 0 | — |
| A2 | `unit_name`: exact match for `unit_id` | Accuracy | 5 | 36, 121, 149, 194, 231 |
| T1 | `updated_at`: earlier than 2024-09-01 is stale | Timeliness | 8 | 16, 21, 30, 191, 192, 256, 261, 282 |

| Measure | Distinct affected rows | Score |
|---|---:|---:|
| Uniqueness | 10 | 96.6% |
| Completeness | 8 | 97.3% |
| Validity | 17 | 94.3% |
| Consistency | 18 | 93.9% |
| Accuracy | 5 | 98.3% |
| Timeliness | 8 | 97.3% |

No finding is double-counted between dimensions: placeholders are Completeness,
script and controlled-list issues are Consistency, reference mismatches are
Accuracy, and invalid dates are not also counted as stale. `test_check_staff.py`
tests both detection and clean/edge behavior for each dimension, including the
`2024-09-01` boundary. The full rule rationale and remediation choices are in
[`DQ_REPORT.md`](DQ_REPORT.md).
The complete 51-test Python run is captured in `results/pytest-final.txt`.

The Task 5 assistant comparison is captured in `prompts/ajil5.md`. Its
rule-list matched the core dictionary and introduced no unsupported business
rule. It omitted exact placeholder examples, the later-row-only duplicate
decision, and the no-double-counting rationale; those are explicit in the
implementation and report.

For the privacy exercise, 60 records have singleton
`(unit_id, job_title, education)` combinations (`k=1`). If publishing this
fictional staff list, direct identifiers such as names, email, and staff IDs
should be removed or replaced, and rare units, job titles, education levels,
rooms, and dates should be generalized or suppressed. Removing names and
emails alone is insufficient because combinations of quasi-identifiers can
still single out records. The reported `k=1` count demonstrates this risk; it
does not prove re-identification of any person.

## What remains incomplete

- Only GitHub Copilot Auto was used in the captured interactions; a second
  independent assistant has not been used.
- `check_data.py` was not authored non-AI-first. This cannot be made true
  retroactively.
- The blind code-only Task 2 comparison was not run.
- Student name/code are intentionally absent from this public copy and must
  be supplied privately by the student if required.
- The student must submit the public repository URL in the course's Teams
  assignment and press **Turn in** before the deadline. This repository does
  not claim that submission was made.

## Conclusion

1. Task 1 turned R1–R5 into 10 reviewed login cases and kept unspecified lock and account behavior as questions.
2. Task 2 exposed and fixed validator disagreements while preserving test-first evidence and documenting ambiguous email interpretations.
3. Task 3 showed that both a structural CSS locator and an accessible role locator survived these two demos, with the role locator expressing intent more clearly.
4. Task 4's synthetic data passed on the first run, while a deliberately defective fixture proved the checker detects each required issue type.
5. Task 5 found measurable quality issues without altering the protected staff data or inventing unsupported rules.
6. AI was most useful for generating test and rule candidates, but one assistant cannot provide the requested independent second opinion.
7. Candidate output still required human review: some login cases assumed behavior that R1–R5 never specify.
8. In workplace use, AI can accelerate drafts, while humans verify them against requirements, tests, and source evidence before release.
