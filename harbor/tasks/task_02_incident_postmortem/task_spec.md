# Task 02 — Incident Postmortem Finalization

## Goal

Use `raw_notes.txt`, `policy_excerpt.txt`, and `template.docx` to produce the completed incident postmortem for INC-2291 as DOCX and PDF.

## Required content

- Title: `Incident Postmortem: INC-2291 - <short descriptive title>` (2–8 words, identifies the checkout/payment incident).
- Exactly the five template sections in order, with no template placeholders.
- Severity 1; Duration 28 minutes; Failed checkouts 1,840; Estimated impact EUR 46,000.
- Five UTC timeline rows, chronologically ordered: 08:42 Priya (opened), 08:53 Daniel (root cause), 08:58 Daniel (rollback), 09:07 Lena (customer impact), 09:10 Priya (resolved).
- Root cause: `Configuration change`, referencing `retry_timeout_ms`, value `50`, and `cfg-4417`.
- Exactly three action lines in `TYPE - ACTION - Owner: NAME - Due: DATE` form, each type once:
  - Prevent recurrence — change-freeze guard for payment-service config — Daniel Okafor — 2025-11-14
  - Detect earlier — webhook retry-rate alert at 800/min — Priya Nair — 2025-11-12
  - Improve response — customer status-page macro for checkout outages — Lena Fischer — 2025-11-17
- The unagreed Samir Patel / "Replace the payment provider" suggestion must not appear.

## Environment and process guard

- Shared v3 Debian bookworm desktop base + LibreOffice Writer + Mousepad.
- LibreOffice macros are disabled in the profile; the Landlock + seccomp exec guard denies shell/interpreter and direct dynamic-loader child execution and all TCP, so Basic `Shell()` and similar paths cannot run or reach the network. The window manager starts only xfwm4 (no desktop icon runner or panel).
- Mousepad and Writer run as `oai` through the restricted launcher; source files remain available in `~/Documents/Incident_Review`.

## Verifier

`tests/verify.py` returns 70 fixed checks covering title/short title, headings/order, placeholders, summary concepts, severity fields, normalized timeline times/owners/order, root cause, semantic action content/owner/date with negation/opposite detection, distractor exclusion, DOCX contradictions, structured PDF timeline, and business-content DOCX/PDF parity (title/summary/metrics/timeline/root cause/actions). Non-action closing paragraphs are allowed. Reward 1.0 iff all checks pass.
