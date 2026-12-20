# Task 5 prompt and rule-list comparison

- Assistant: GitHub Copilot (Auto; the runtime did not expose a concrete model name)
- Captured: 2026-12-20
- Status: generated during this session's audit; the supplied employee records are fictional.

## Prompt

Using the complete `../DATA_DICTIONARY.md` and the first 10 data rows of
`../staff.csv` below, list data-quality checks grouped under the six
dimensions defined in the dictionary. Do not invent business rules that are
not specified. Do not claim that 10 rows are enough to calculate findings for
the full dataset.

```csv
S10001,Мишээл,Оюунчимэг,U10,Номын сан,Ахлах мэргэжилтэн,Магистр,oyuunchimeg.m@example.edu,1321,430,2002-04-16,2025-09-28
S10002,Золзаяа,Цолмон,U03,Мэдээллийн системийн тэнхим,Профессор,Доктор,tsolmon.z@example.edu,9224,432,1999-10-17,2026-05-15
S10003,Батжаргал,Одгэрэл,U04,Математикийн тэнхим,Багш,Бакалавр,odgerel.b@example.edu,5723,223б,2013-02-01,2025-09-02
S10004,Нарантуяа,Ганзориг,U08,Санхүүгийн алба,Менежер,Магистр,ganzorig.n@example.edu,7488,513,2026-04-02,2026-04-13
S10005,Алтанцэцэг,Эрдэнэ,U01,Компьютерийн ухааны тэнхим,Багш,Доктор,erdene.a@example.edu,3553,119,2021-07-07,2025-10-06
S10006,Баярмаа,Нямдорж,U03,Мэдээллийн системийн тэнхим,Дэд профессор,Доктор,nyamdorj.b@example.edu,2089,404а,2014-01-16,2025-09-22
S10007,Нямдорж,Энхтуяа,U11,Мэдээллийн технологийн төв,Мэргэжилтэн,Магистр,enkhtuyaa.n@example.edu,6860,533,2024-05-05,2026-06-11
S10008,Батжаргал,Лхагва,U09,Хүний нөөцийн алба,Нягтлан бодогч,Магистр,lkhagva.b@example.edu,5812,213а,2020-02-06,2026-05-01
S10009,Золзаяа,Батжаргал,U09,Хүний нөөцийн алба,Ахлах мэргэжилтэн,Бакалавр,batjargal.z@example.edu,5388,124,2011-09-19,2025-10-16
S10010,Бат,Пүрэв,U06,Хэл шинжлэлийн тэнхим,Дэд профессор,Магистр,purev.b@example.edu,1652,127,2009-11-25,2026-07-06
```

## Captured rule-list response

- **Uniqueness:** flag later exact duplicate rows; flag a `staff_id` reused for a different person.
- **Completeness:** report required values that are empty or use a documented placeholder.
- **Validity:** check the `S` plus five-digit ID; one dotted email; optional four-digit phone and room shape when present; ISO date shape; `hire_date` not after the as-of date.
- **Consistency:** check names use only the permitted Cyrillic characters and hyphen with no extra spaces; check exact job-title and education lists.
- **Accuracy:** check `unit_id` exists in `units.csv` and `unit_name` exactly matches that reference.
- **Timeliness:** flag valid `updated_at` dates earlier than 2024-09-01.
- **Privacy:** count singleton groups for `(unit_id, job_title, education)`; do not treat removal of names as proof of anonymity.

## Comparison with the implemented rules

The output matched the core dictionary checks and proposed no unsupported
business rule. It did not enumerate the exact placeholder tokens, explain
that invalid dates belong to Validity rather than Timeliness, or state that
the full-row duplicate rule flags only the later row; those details are made
explicit in `../DQ_REPORT.md` and `../check_staff.py`. The first 10 sample rows
contain no failures, so they cannot establish the full-dataset counts. No
second assistant was used.
