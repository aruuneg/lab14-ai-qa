# Task 1 prompt and candidate output

- Assistant: GitHub Copilot (Auto; the runtime did not expose a concrete model name)
- Captured: 2026-12-20
- Status: generated during this session's audit; this is not a reconstruction of a historical interaction.

## Prompt

Using only these login requirements, generate exactly 15 functional, negative,
boundary, and security test-case candidates. For every candidate, cite one of
R1–R5 and give steps and an expected result. Put assumptions not established
by the requirements in a separate “Clarification questions” section; do not
silently treat assumptions as requirements.

R1. The user enters their registered email address.
R2. Entering the correct password logs the user in to the Dashboard.
R3. Three incorrect password attempts temporarily lock the account.
R4. A show/hide password toggle is available.
R5. Submitting an empty email shows a validation error.

## Captured candidate response

| Candidate | Requirement | Steps | Expected result |
|---|---|---|---|
| C01 | R1 | Enter a registered email in the email field. | The value is accepted as the account identifier without a field error. |
| C02 | R2 | Submit a registered email with its correct password. | Login succeeds and the Dashboard appears. |
| C03 | R3 | Submit one incorrect password. | Login is rejected; the account is not locked yet. |
| C04 | R3 | Submit a second incorrect password for the same account. | Login is rejected; the account is not locked yet. |
| C05 | R3 | Submit a third incorrect password for the same account. | Login is rejected and the account becomes temporarily locked. |
| C06 | R3 | Make two incorrect attempts, then submit the correct password. | Login succeeds because the three-attempt threshold has not been reached. |
| C07 | R4 | Enter a password and select Show. | The entered value becomes readable without changing. |
| C08 | R4 | Select Hide after showing the password. | The same value is masked again. |
| C09 | R4 | Toggle visibility repeatedly. | Visibility changes on each toggle and the password value is preserved. |
| C10 | R5 | Leave email empty and submit. | An empty-email validation error appears. |
| C11 | R5 | Leave email empty and submit while monitoring navigation. | The form does not proceed to the Dashboard. |
| C12 | R2 | Enter the correct password for a registered account. | Authentication succeeds. |
| C13 | R1 | Enter an email not registered to an account. | The account is rejected. |
| C14 | R5 | Enter only spaces in the email field and submit. | The input is treated as empty and rejected. |
| C15 | R3 | Make three failures and wait exactly 15 minutes. | The account unlocks after the wait. |

## Human review

C01–C10 were retained as the 10 final cases in `../test-cases.md`; C11 and C12
were removed as redundant. C13–C15 were moved to clarification questions:
the requirements do not define unregistered-email behavior, whitespace
normalization, or the lock duration. The final set therefore contains 10
cases, all mapped to R1–R5. This interaction used one assistant; no second
assistant is represented here.
