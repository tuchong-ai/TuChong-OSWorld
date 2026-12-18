# Task 05 — Desktop Inbox Triage and Archive

## Goal

Follow `~/Desktop/triage_policy.txt` using only desktop GUI applications to file all eight items from `~/Inbox`, create the exact Triage tree, handle the byte-identical duplicate, create the root-level zip in Reports, and write the sorted CSV manifest on the Desktop.

## Expected tree and CSV

- `~/Inbox` empty; `triage_policy.txt` unchanged.
- `~/Documents/Triage/{Invoices,Contracts,Reports,Media,Duplicates}` with exactly:
  - `Invoices/INVOICE_NORTHWINDPAPER_2025-10-04.pdf`
  - `Contracts/CONTRACT_BLUEHARBORLLC_2025-11-01.pdf`
  - `Reports/notes_client_call.txt`, `q4_metrics.md`, `vendor_quote.txt`, `2025-Q4-reports.zip` (zip contains the three report files at root)
  - `Media/whiteboard_photo.png`, `warehouse_door.jpg`
  - `Duplicates/invoice_draft.pdf` (byte-identical to the kept invoice)
- `~/Desktop/triage_report.csv`: UTF-8 (BOM tolerated), header `source_filename,destination_relative_path,category,action`, 8 exact rows sorted by source filename.

## Environment and process guard

- Shared v3 Debian bookworm desktop base + Thunar, Mousepad, Xpdf, Ristretto, File Roller, thunar-archive-plugin, p7zip/zip/unzip.
- **LibreOffice and real Chromium are not installed.** A harmless xmessage stub stands in for Chromium so Harbor's computer-1 runtime finds its managed window; it has no browser/code capability.
- All task applications launch through `desktop_guard.py`: Landlock blocks shells/interpreters and all TCP, and a ptrace-mediated seccomp exec guard resolves tracee-view inodes with openat2 no-magic-links and rejects direct/alias dynamic-loader execution from guarded processes; D-Bus user-service activation is excluded. The Thunar profile allows only the GUI apps, native `.tap` helper/plugin, XFCE helpers and runtime libraries — no zip/unzip/mv/rm/file-roller — so Thunar's "Open With → custom command" field cannot run archive/file CLI utilities.
- Thunar archive actions use the native compiled `file-roller.tap` helper (no shell, no exec): it forwards validated `create`/`extract-here`/`extract-to` requests over a private Unix socket to `t05_archive_dispatcher.py`, which spawns File Roller under the separate `archive-t05` profile (the only profile allowing file-roller/zip/unzip/mv/rm). Xpdf is a direct symlink to xpdf.real; 7z PATH wrappers are removed (File Roller uses the zip backend).
- XFCE's failsafe session starts only xfwm4: no panel, desktop icon runner, or app launcher. Xfce terminal/appfinder binaries and launcher desktop entries are removed, and Thunar UCA state is removed.

## Verifier

`tests/verify.py` returns 21 fixed checks: inbox empty, policy unchanged, exact Triage file/directory sets, golden byte equality for PDFs/reports/images, duplicate equality/content, valid zip with exact members/content, and CSV header/count/order/rows. Reward 1.0 iff all checks pass.
