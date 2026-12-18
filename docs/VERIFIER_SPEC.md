# Verifier Specification

Each task has a self-contained Python verifier at
`harbor/tasks/<dir>/tests/verify.py` using only the standard library plus the
pinned packages in its `tests/Dockerfile`. Verifiers read artifacts through
`ARTIFACT_ROOT` (Harbor copies collected artifacts into a verifier container;
the OSWorld adapter extracts an artifact bundle into a temporary root) and
write `reward.json` and `checks.json` to `VERIFIER_DIR`.

**Reward rule (all tasks):** `reward = 1.0` iff every fixed check passes;
otherwise `0.0`. There is no partial-credit reward. `partial_score` reports
the fraction of goal checks passed for diagnostics only. Missing, corrupt, or
unreadable artifacts fail closed with `reward = 0.0`.

## Summary

| Task | Checks | Goal / invariant | Focus |
|---|---:|---|---|
| `task_01_vendor_reconciliation` | 87 | 84 / 3 | Workbook structure + values + PDF + original invariants |
| `task_02_incident_postmortem` | 70 | 70 / 0 | Template completion, policy facts, semantic actions, PDF/DOCX parity |
| `task_03_order_exceptions` | 48 | 25 / 23 | Exact state + semantic credit reason + segment-aware email |
| `task_04_workshop_scheduling` | 26 | 15 / 11 | Exact event/invitation state + collateral invariants |
| `task_05_inbox_triage` | 21 | 20 / 1 | Byte-exact file tree + archive + CSV manifest |

## task_01 — Vendor Ledger Reconciliation (87 checks)

- Reviewed workbook exists, is valid XLSX, keeps `Transactions`, `FX Rates`
  and adds `Reconciliation`.
- `Transactions`: exactly 12 data rows, unique transaction IDs, no duplicate
  rows, source columns A:I preserved exactly, no extra cells beyond K/row 13;
  `Amount (USD)` in J and `Duplicate?` in K for every row, compared with a
  0.005 currency tolerance; duplicate flags for all 12 rows; FX Rates sheet
  unchanged.
- `Reconciliation`: alphabetical Department rows with exact Approved USD values
  and a `TOTAL` row (5710), no extra rows; a column chart (`barDir=col`)
  referencing the four department values.
- Reviewed PDF: valid, contains the Transactions header/rows/values/duplicate
  flags, FX table, Reconciliation table, TOTAL, and chart evidence.
- Original `Vendor_Ledger.xlsx` remains unchanged.

## task_02 — Incident Postmortem Finalization (70 checks)

- Reviewed DOCX and PDF exist, are valid, have no remaining placeholders,
  have a short descriptive title and required section headings, and satisfy
  DOCX ↔ PDF parity checks.
- Required policy facts: severity 1, 28-minute duration, 1,840 failed
  checkouts, estimated impact EUR 46,000, five chronological UTC timeline rows
  with time/event/owner, affirmative root-cause explanation with category
  configuration change and `cfg-4417` / `retry_timeout_ms` / value 50.
- Exactly three agreed action items with matching type, action text, owner,
  and due date (including semantic paraphrase/negation handling); unagreed
  suggestions and contradictions are rejected in both files.

## task_03 — Order Exception Resolution (48 checks)

- State file valid JSON with exact order key set; per-order static fields and
  expected values:
  - `ORD-2041` status `Ready to ship`, address `14 Harbor Lane, Portland, OR`,
    total 260, items resolved.
  - `ORD-2042` replacement item `MUG-CERAMIC-04-PLUS` / `Stoneware Mug Set Plus`
    qty 5 @ 46, status `Ready to ship`, total 230.
  - `ORD-2043` status `Cancelled`, total 318.
- Exact inventory levels (including `DESK-LAMP-01` 9→5, `PLUS` 7→2, original
  out-of-stock SKU 0), unchanged charges, exactly one credit for `ORD-2043`
  with amount 318, reference `CHG-9002`, status `issued`, and a reason that
  affirmatively explains the duplicate charge (rejects negation, questions,
  hedging, and opposite/wrong-fee reasons).
- Exactly one new outgoing email to `ops@harborops.test`; initial inbox
  message unchanged; email must mention all three orders with correct status
  and totals, without negation or contradiction (segment-aware parsing, strict
  amount association, case-insensitive order IDs).
- `ORD-2044` and all unrelated records/state unchanged; no extra messages,
  credits, inventory or charge changes.

## task_04 — Workshop Scheduling (26 checks)

- State file valid JSON; people, rooms, messages, and existing events remain
  unchanged; the temporary hold is removed.
- Exactly one new event with the expected title, date, start/end time, 90-minute
  duration, room, video link, and all four attendees; no duplicate or extra
  events.
- Exactly four invitations matching the new event and attendees, with exact
  people, emails, and `sent` status; unrelated state is preserved.

## task_05 — Inbox Triage and Archive (21 checks)

- `~/Inbox` empty; `~/Desktop/triage_policy.txt` unchanged.
- Exact `~/Documents/Triage` directory and file sets under `Invoices`,
  `Contracts`, `Reports`, `Media`, `Duplicates` (no missing/extra files).
- Byte-exact golden equality for PDFs, reports, and images; duplicate file
  byte-identical to the kept invoice.
- `Reports/2025-Q4-reports.zip` is a valid archive containing exactly the three
  report files at root with matching content.
- `~/Desktop/triage_report.csv`: header
  `source_filename,destination_relative_path,category,action`, exactly eight
  rows sorted by source filename with exact values (UTF-8 BOM tolerated).

## Independent verifier testing

During v3 release validation, the verifiers were tested with a
declaration-driven mutation matrix (Oracle, NOP, positive/negative mutation,
contradiction, negation, duplicate, missing, extra, cross-file inconsistency,
adversarial corrupt input, and regression cases). Expected rewards are declared
by the test cases, not derived from the verifier. All five public tasks passed
104/104 independent cases (task_01 18, task_02 25, task_03 29, task_04 16,
task_05 16); see the validation summary in `DATA_CARD.md` (Release Evidence)
and the GitHub Release notes.

Semantic boundaries that are intentionally not auto-adjudicated are limited to
free-form prose quality beyond the required facts, creative synonyms outside
the verifier's configured keyword groups (fail-closed), and alternative valid
encodings not covered by the tested golden formats.
