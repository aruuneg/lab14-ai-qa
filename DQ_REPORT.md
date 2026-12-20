# Staff data-quality report

## Scope and method

The checks use only `DATA_DICTIONARY.md` and `units.csv`. The dictionary says
the records are fictional and sets the as-of date to `2026-09-01`; the source
files were not edited. The dataset contains 296 data rows (CSV lines 2–297).
The implementation counts distinct affected rows per dimension, so multiple
findings on a row do not reduce that dimension's score more than once.

The source-file SHA-256 values match those recorded before implementation:

| Protected file | SHA-256 |
|---|---|
| `DATA_DICTIONARY.md` | `62fa1e4c37d608c908d7a4f2372f18298eef8ff3bf7ceeb2ea5591448344e7fa` |
| `staff.csv` | `d234997c1f2936a4ff4bcd9f1c32157dd72757202c9740f5bf8efbbb5bdf87ea` |
| `units.csv` | `f82c0f7f72faa650835a6479e4ecaa690b1055a8e775ed93ad3b2260db3f4b79` |

| Measure | Affected rows | Row score |
|---|---:|---:|
| Uniqueness | 10 | 96.6% |
| Completeness | 8 | 97.3% |
| Validity | 17 | 94.3% |
| Consistency | 18 | 93.9% |
| Accuracy | 5 | 98.3% |
| Timeliness | 8 | 97.3% |

Scores use `(296 - distinct affected rows) / 296`. The complete row-level
findings and printed summary are preserved in `results/staff-audit.txt`.

## Rule decisions

- **Uniqueness:** a byte-for-byte field-value duplicate flags the later row;
  a repeated non-placeholder `staff_id` flags later rows assigned to a
  different `(lastname, firstname)` pair.
- **Completeness:** checks the dictionary's required fields against empty,
  whitespace-only, `-`, `0`, `мэдээлэл байхгүй`, and `байхгүй` values.
  Optional phone and room fields are not required.
- **Validity:** checks staff-ID shape, one dotted email address, optional
  four-digit phone and room shape, and exact ISO dates. `hire_date` after the
  as-of date is invalid. Missing/placeholder values are handled only by
  completeness.
- **Consistency:** checks names for Cyrillic-only spelling without extra
  spaces (a hyphen is allowed), and checks exact `job_title` and `education`
  controlled-list values. Those fields are assigned to consistency rather
  than also counted as validity issues.
- **Accuracy:** checks `unit_id` membership in `units.csv` and exact
  `unit_name` correspondence. A missing unit ID/name remains a completeness
  finding rather than being repeated here.
- **Timeliness:** flags valid `updated_at` dates strictly earlier than
  `2024-09-01`. Invalid dates are reported by validity only; the threshold
  date itself is not stale.
- **k-anonymity:** using `(unit_id, job_title, education)`, 60 records have a
  singleton combination (`k=1`). This is the count of records in singleton
  groups, not a claim that the dataset meets a larger anonymity threshold.

## Tests and limitations

`test_check_staff.py` includes at least a finding and a clean/edge assertion
for every quality dimension, plus two k-anonymity cases. In particular, it
checks placeholder handling, empty optional values, valid Cyrillic room
suffixes and hyphenated names, reference matches, the exact date boundary,
and avoiding duplicate timeliness findings for invalid dates.

The dictionary does not define a full international email grammar or Unicode
normalization policy. The checker applies a simple `local@domain.tld` shape;
it does not attempt to infer whether a name or reference value is factually
true beyond the specified rules. `test.com` matching in Task 2 is treated as
an exact, case-insensitive domain match; subdomains and lookalike suffixes are
not rejected.
