# Lab 14, Task 1: AI test-case review

## Source and capture note

The task brief asks for 10–15 tests derived from R1–R5. In this workspace, the
available source for those requirements is the specification in `validators.py`:
R1 requires exactly one `@`; R2 requires a dot after it; R3 requires a
non-empty local part; R4 rejects the exact `test.com` domain; R5 defines the
three password-strength categories. The candidate cases below were generated
in this Copilot session from that source. This is not a second-assistant
interaction, and the session does not expose a concrete model identifier.

## Captured candidate output and review

| ID | Requirement | Input | Expected | Review |
|---|---|---|---|---|
| E1 | R1–R3 | `user@example.com` | valid | Baseline positive case. |
| E2 | R1–R3 | `user@sub.example.com` | valid | A dotted subdomain remains valid. |
| E3 | R3 | `@example.com` | invalid | Empty local part. |
| E4 | R1 | `userexample.com` | invalid | Missing `@`. |
| E5 | R1 | `user@@example.com` | invalid | More than one `@`. |
| E6 | R2 | `user@example` | invalid | No dot after `@`. |
| E7 | R4 | `user@test.com` | invalid | Exact blocked domain. |
| E8 | R4 | `user@TEST.COM` | invalid | Domain matching is treated case-insensitively. |
| E9 | R4 | `user@test.com.evil` | valid | Not the exact blocked domain. |
| E10 | R4 | `user@sub.test.com` | valid | A subdomain is not the exact blocked domain. |
| P1 | R5 | empty string | weak | Length is below eight. |
| P2 | R5 | `abc1234` | weak | Seven characters, despite having letters and digits. |
| P3 | R5 | `abc12345` | strong | Exactly eight, with letters and digits. |
| P4 | R5 | `abcdefgh` | medium | Meets length only. |
| P5 | R5 | `12345678` | medium | Meets length only. |

## Exclusions and interpretation

- No full RFC email validation is required; the specified checks are applied
  literally.
- R4 is interpreted as the exact domain `test.com`, case-insensitively. The
  text does not say to reject subdomains or lookalike suffixes.
- Whitespace normalization, non-string inputs, Unicode password categories,
  and password policy beyond length/letter/digit presence are unspecified and
  are not asserted.

The executable specification is `tests_ai/test_validators.py`.
