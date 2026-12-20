# Task 1 — Login test cases reviewed from R1–R5

The source requirements are the login requirements in the assignment, not the
email/password validator rules in `validators.py`. The AI suggested 15 cases;
10 are retained below and five are removed: two are redundant and three
require clarification because R1–R5 do not define them. The prompt and
complete candidate response
are recorded in [`prompts/ajil1.md`](prompts/ajil1.md).

| ID | Requirement | Steps | Expected result |
|---|---|---|---|
| TC-01 | R1 | Enter the email address of a registered account in the email field. | The registered email is accepted as the account identifier without an email-field validation error. |
| TC-02 | R2 | Enter a registered email and its correct password; submit. | Authentication succeeds and the Dashboard is displayed. |
| TC-03 | R3 | Enter a registered email and an incorrect password once; submit. | The attempt is rejected; the account is not yet locked. |
| TC-04 | R3 | Enter an incorrect password for the same account a second time; submit. | The attempt is rejected; the account is not yet locked. |
| TC-05 | R3 | Enter an incorrect password for the same account a third time; submit. | The attempt is rejected and the account is temporarily locked. |
| TC-06 | R3 | Make two incorrect attempts, then submit the correct password. | The correct credentials still allow login; the lock threshold has not been reached. |
| TC-07 | R4 | Enter a password while masked, then activate the show-password control. | The entered password becomes readable; its value is unchanged. |
| TC-08 | R4 | Show the entered password, then activate the hide-password control. | The same value is masked again. |
| TC-09 | R4 | Toggle show then hide repeatedly for one entered password. | Each toggle changes visibility only; the entered value is preserved. |
| TC-10 | R5 | Leave the email field empty and submit the form. | A validation error is shown for the empty email field. |

## Review decisions

| Candidate | Decision | Reason |
|---|---|---|
| Registered email can be entered | Retained as TC-01 | Directly exercises R1. |
| Correct password reaches Dashboard | Retained as TC-02 | Directly exercises R2. |
| First and second incorrect passwords do not lock | Retained as TC-03 and TC-04 | Boundary checks for the three-attempt threshold in R3. |
| Third incorrect password temporarily locks | Retained as TC-05 | Directly exercises R3. |
| Correct password after two failures succeeds | Retained as TC-06 | Boundary case before R3's threshold. |
| Show, hide, and repeated toggles | Retained as TC-07–TC-09 | Directly exercises R4 and checks value preservation. |
| Empty email shows an error | Retained as TC-10 | Directly exercises R5. |
| Unregistered email is rejected | Excluded; clarify | R1 says to enter a registered email but does not state the behavior for an unregistered one. |
| Whitespace-only email is treated as empty | Excluded; clarify | R5 says “empty”; whitespace trimming behavior is not specified. |
| Lock lasts exactly 15 minutes | Excluded; clarify | R3 says “temporarily” but gives no duration. |
| Correct password is rejected throughout lockout | Excluded; clarify | R3 does not define whether correct credentials are blocked during the lock period. |
| Lockout counter survives a password reset | Excluded; clarify | Password-reset behavior is outside R1–R5. |

## Questions requiring product clarification

- Should an unregistered email produce the same error as a wrong password?
- Does whitespace-only input count as an empty email?
- What ends the temporary lock, and can correct credentials work during it?
- Does any password reset clear the failed-attempt counter?

These are test-design cases only; this repository does not contain a login
application implementing R1–R5.
