# Staff data-quality report

## Scope and method

The checks use only `DATA_DICTIONARY.md` and `units.csv`; neither reference
file nor `staff.csv` was edited. The dataset has 296 data rows (CSV lines
2–297), and line numbers below include the header as line 1. Scores use
`(296 - distinct affected rows) / 296`; a row with multiple findings in one
dimension is counted once for that dimension.

The source-file SHA-256 values match the recorded starter values:

| Protected file | SHA-256 |
|---|---|
| `DATA_DICTIONARY.md` | `62fa1e4c37d608c908d7a4f2372f18298eef8ff3bf7ceeb2ea5591448344e7fa` |
| `staff.csv` | `d234997c1f2936a4ff4bcd9f1c32157dd72757202c9740f5bf8efbbb5bdf87ea` |
| `units.csv` | `f82c0f7f72faa650835a6479e4ecaa690b1055a8e775ed93ad3b2260db3f4b79` |

`results/profile-staff.txt` records the frequency of every observed value in
each column, along with distinct non-placeholder and empty/placeholder row
counts.

## Rule decisions and results

| Rule | Dictionary row(s) | Measure | Findings | Example line | Where to correct |
|---|---|---|---:|---:|---|
| U1 | Duplicate policy; all fields | Uniqueness | 6 | 104 | Source system or record owner; remove/merge the later duplicate at source. |
| U2 | `staff_id` | Uniqueness | 4 | 117 | Source identity system; assign one ID to one person. |
| C1 | Required fields and missing-value agreement | Completeness | 8 | 29 | Source entry form/system; reject missing and documented placeholder values. |
| V1 | `staff_id` | Validity | 0 | — | Source system validation. |
| V2 | `email` | Validity | 9 | 20 | Source system; validate one dotted address before export. |
| V3 | `ext_phone` | Validity | 0 | — | Source system validation when supplied. |
| V4 | `room` | Validity | 3 | 91 | Source system validation when supplied. |
| V5 | `hire_date` | Validity | 3 | 58 | Source system; parse calendar-valid ISO dates. |
| V6 | `hire_date` and as-of date | Validity | 2 | 46 | Source system; reject dates after 2026-09-01. |
| V7 | `updated_at` | Validity | 0 | — | Source system date validation. |
| C2 | `lastname`, `firstname` | Consistency | 13 | 14 | Source entry form or identity system; constrain script and whitespace. |
| C3 | `job_title` controlled list | Consistency | 0 | — | Maintain the source-system controlled list. |
| C4 | `education` controlled list | Consistency | 5 | 76 | Maintain the source-system controlled list. |
| A1 | `unit_id` and `units.csv` | Accuracy | 0 | — | Unit reference/master data if a future mismatch appears. |
| A2 | `unit_name` and `units.csv` | Accuracy | 5 | 36 | Unit master/reference system; correct the source mapping. |
| T1 | `updated_at` and stale-date rule | Timeliness | 8 | 16 | Source workflow; refresh the record in the system of record. |

The rule-specific line numbers are:

| Rule | Data-file lines |
|---|---|
| U1 | 104, 165, 227, 242, 275, 292 |
| U2 | 117, 144, 238, 241 |
| C1 | 29, 56, 66, 69, 105, 141, 143, 160 |
| V1 | — |
| V2 | 20, 72, 97, 113, 125, 151, 163, 243, 270 |
| V3 | — |
| V4 | 91, 152, 219 |
| V5 | 58, 147, 295 |
| V6 | 46, 274 |
| V7 | — |
| C2 | 14, 38, 55, 74, 99, 100, 102, 118, 172, 186, 218, 262, 288 |
| C3 | — |
| C4 | 76, 122, 130, 182, 225 |
| A1 | — |
| A2 | 36, 121, 149, 194, 231 |
| T1 | 16, 21, 30, 191, 192, 256, 261, 282 |

| Measure | Distinct affected rows | Score |
|---|---:|---:|
| Uniqueness | 10 | 96.6% |
| Completeness | 8 | 97.3% |
| Validity | 17 | 94.3% |
| Consistency | 18 | 93.9% |
| Accuracy | 5 | 98.3% |
| Timeliness | 8 | 97.3% |

The full command output, including row findings, summary, and k-anonymity
count, is `results/check_staff.txt`.

## Interpretation and limitations

- **Uniqueness:** U1 flags only a later byte-for-byte duplicate. U2 flags a
  reused non-placeholder `staff_id` only when the `(lastname, firstname)`
  pair differs.
- **Completeness:** C1 checks required fields against empty, whitespace-only,
  `-`, `0`, `мэдээлэл байхгүй`, and `байхгүй`. Optional phone and room fields
  are not required.
- **Validity:** formats are checked only for present values. Hire dates after
  the dictionary's as-of date are invalid; invalid `updated_at` dates are
  reported here, not again as stale.
- **Consistency:** name-script and controlled-list violations belong here,
  rather than being double-counted as Validity.
- **Accuracy:** only the `unit_id`/`unit_name` cross-check is supported by the
  supplied reference. It does not prove that a person's name or job facts are
  true.
- **Timeliness:** a valid `updated_at` strictly before `2024-09-01` is stale;
  the cutoff date itself is not stale.
- **k-anonymity:** using `(unit_id, job_title, education)`, 60 records fall
  into singleton groups (`k=1`). This is not a claim that the dataset meets a
  stronger anonymity threshold.

`test_check_staff.py` has finding and clean/edge tests for each of the six
dimensions, including the exact timeliness boundary, optional values,
placeholder values, Cyrillic/hyphenated names, reference matches, and
avoiding duplicate timeliness findings for invalid dates.
