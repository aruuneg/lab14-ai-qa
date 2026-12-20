# Task 4 prompt and synthetic-user output

- Assistant: GitHub Copilot (Auto; the runtime did not expose a concrete model name)
- Captured: 2026-12-20
- Status: generated during this session's audit; no personal data was used.

## Prompt

Generate exactly 20 rows of synthetic user data as CSV with the exact header
`name,email,age,country,role`. Use obviously fictional sample names and
addresses under the reserved `example.test` domain; do not include real
people's personal information. Keep every age an integer strictly between 0
and 120. Make every required field non-empty and every email unique and
well-formed. Return CSV only.

## Captured output

```csv
name,email,age,country,role
Alex Sample,user001@example.test,22,Mongolia,QA Analyst
Jordan Example,user002@example.test,23,Canada,Data Analyst
Casey Placeholder,user003@example.test,24,Japan,Software Tester
Taylor Demo,user004@example.test,25,Kenya,Product Designer
Morgan Fiction,user005@example.test,26,Chile,QA Analyst
Riley Sample,user006@example.test,27,Nepal,Data Analyst
Sam Example,user007@example.test,28,Finland,Software Tester
Avery Placeholder,user008@example.test,29,Portugal,Product Designer
Quinn Demo,user009@example.test,30,Mongolia,QA Analyst
Jamie Fiction,user010@example.test,31,Canada,Data Analyst
Parker Sample,user011@example.test,32,Japan,Software Tester
Cameron Example,user012@example.test,33,Kenya,Product Designer
Drew Placeholder,user013@example.test,34,Chile,QA Analyst
Skyler Demo,user014@example.test,35,Nepal,Data Analyst
Robin Fiction,user015@example.test,36,Finland,Software Tester
Emerson Sample,user016@example.test,37,Portugal,Product Designer
Finley Example,user017@example.test,38,Mongolia,QA Analyst
Hayden Placeholder,user018@example.test,39,Canada,Data Analyst
Reese Demo,user019@example.test,40,Japan,Software Tester
Rowan Fiction,user020@example.test,41,Kenya,Product Designer
```

The output is saved as `../users.csv`. It passes the first run, so no
regeneration or prompt revision was needed. `users-bad.csv` is a separate
human-seeded negative fixture; it is deliberately 19 rows and includes a
duplicate email, malformed email, empty role, and out-of-range age. The
checker reports all five issue types, including the row-count mismatch, in
`../results/check-bad.txt`.
