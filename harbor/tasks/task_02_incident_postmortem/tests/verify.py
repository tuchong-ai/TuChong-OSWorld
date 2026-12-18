#!/usr/bin/env python3
"""Independent verifier for task_02 (incident postmortem finalization).

v3 adds semantic action-intent/negation checks, structured PDF timeline
checks, contradiction checks on the DOCX, and business-field DOCX/PDF parity
(title, summary, metrics, timeline, root cause, actions).  The parity checks
compare normalized business content, not raw hashes or formatting.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

from docx import Document
from pypdf import PdfReader

EXPECTED_FILE = Path(__file__).resolve().parent / "expected.json"
EXPECTED = json.loads(EXPECTED_FILE.read_text(encoding="utf-8"))
HEADINGS = EXPECTED["headings"]
INCIDENT_ID = EXPECTED["incident_id"]
SEVERITY = EXPECTED["severity"]
DURATION_MINUTES = EXPECTED["duration_minutes"]
FAILED_CHECKOUTS = EXPECTED["failed_checkouts"]
IMPACT_EUR = EXPECTED["impact_eur"]
TIMELINE = EXPECTED["timeline"]
ROOT_CAUSE_CATEGORY = EXPECTED["root_cause_category"]
ROOT_CAUSE_TOKENS = EXPECTED["root_cause_tokens"]
ROOT_CAUSE_VALUE = EXPECTED["root_cause_value"]
ACTIONS = EXPECTED["actions"]
SHORT_TITLE_MIN_WORDS = EXPECTED["short_title_min_words"]
SHORT_TITLE_MAX_WORDS = EXPECTED["short_title_max_words"]
SHORT_TITLE_KEYWORDS = EXPECTED["short_title_keywords"]
FORBIDDEN_DOCUMENT_TERMS = EXPECTED["forbidden_document_terms"]
MONTHS = {"11": r"nov(?:ember)?"}
ACTION_TYPES = [a["type"] for a in ACTIONS]
OWNER_NAMES = sorted({t["owner"] for t in TIMELINE}, key=len, reverse=True)

EXPECTED_CHECK_NAMES = [
    "final_docx_valid",
    "title_present",
    "short_title_descriptive",
    "no_placeholders",
    "headings_in_order",
    "heading_1",
    "heading_2",
    "heading_3",
    "heading_4",
    "heading_5",
    "summary_nonempty",
    "summary_mentions_checkout",
    "summary_mentions_config",
    "summary_mentions_resolution",
    "severity_1",
    "duration_28_minutes",
    "failed_checkouts_1840",
    "estimated_impact_46000_eur",
    "timeline_five_events",
    "timeline_row_1",
    "timeline_row_2",
    "timeline_row_3",
    "timeline_row_4",
    "timeline_row_5",
    "timeline_chronological",
    "root_cause_category_configuration_change",
    "root_cause_affirmative",
    "root_cause_mentions_retry_timeout_ms",
    "root_cause_mentions_value_50",
    "root_cause_mentions_cfg_4417",
    "actions_exactly_three",
    "action_prevent_recurrence_once",
    "action_prevent_recurrence_details",
    "action_detect_earlier_once",
    "action_detect_earlier_details",
    "action_improve_response_once",
    "action_improve_response_details",
    "unagreed_suggestion_excluded",
    "docx_no_contradictions",
    "final_pdf_valid",
    "pdf_has_incident_id",
    "pdf_has_short_title",
    "pdf_has_root_cause_category",
    "pdf_has_action_types",
    "pdf_action_types_once",
    "pdf_has_duration",
    "pdf_has_failed_count",
    "pdf_has_impact",
    "pdf_has_severity",
    "pdf_has_timeline_times",
    "pdf_timeline_five_events",
    "pdf_timeline_row_1",
    "pdf_timeline_row_2",
    "pdf_timeline_row_3",
    "pdf_timeline_row_4",
    "pdf_timeline_row_5",
    "pdf_timeline_chronological",
    "pdf_has_participants",
    "pdf_has_root_cause_details",
    "pdf_has_action_due_dates",
    "pdf_actions_match",
    "pdf_has_summary_facts",
    "pdf_no_placeholders",
    "pdf_no_contradictions",
    "docx_pdf_parity_title",
    "docx_pdf_parity_summary",
    "docx_pdf_parity_metrics",
    "docx_pdf_parity_timeline",
    "docx_pdf_parity_root_cause",
    "docx_pdf_parity_actions",
]

INVARIANT_CHECKS: set[str] = set()


def finalize_checks(checks: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], float, int, int]:
    by_name = {c["name"]: c for c in checks}
    final: list[dict[str, Any]] = []
    for name in EXPECTED_CHECK_NAMES:
        raw = by_name.get(name)
        if raw is None:
            c = {"name": name, "passed": False, "detail": "not evaluated (missing artifact or section)"}
        else:
            c = {"name": name, "passed": bool(raw.get("passed")), "detail": raw.get("detail", "")}
        if name in INVARIANT_CHECKS:
            c["weight"] = 0
            c["invariant"] = True
        else:
            c["weight"] = 1
        final.append(c)
    goal = [c for c in final if c["weight"] == 1]
    goal_passed = sum(1 for c in goal if c["passed"])
    goal_total = len(goal)
    partial = round(goal_passed / goal_total, 4) if goal_total else 0.0
    return final, partial, goal_passed, goal_total


def norm(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value if value is not None else "")).strip()


def flat_text(value: Any) -> str:
    return norm(
        str(value if value is not None else "")
        .replace("\u2013", "-")
        .replace("\u2014", "-")
        .replace("\u2212", "-")
    )


def _alnum(value: Any) -> str:
    return re.sub(r"[^a-z0-9]+", "", flat_text(value).lower())


def date_present(text: str, year: int, month: int, day: int) -> bool:
    mon = MONTHS.get(f"{month:02d}", r"nov(?:ember)?")
    patterns = [
        rf"\b{year}[-/.]0?{month}[-/.]0?{day}\b",
        rf"\b0?{day}\s+{mon}\.?,?\s+{year}\b",
        rf"\b{mon}\.?\s+0?{day},?\s+{year}\b",
    ]
    return any(re.search(p, text, re.IGNORECASE) for p in patterns)


def contains_any(text_lower: str, variants: list[str]) -> bool:
    return any(v.lower() in text_lower for v in variants)


_TIME_RE = re.compile(r"\b(\d{1,2})[:.](\d{2})\b")


def normalized_time(line: str) -> str | None:
    m = _TIME_RE.search(line)
    if not m:
        return None
    h, mi = int(m.group(1)), int(m.group(2))
    if not (0 <= h <= 23 and 0 <= mi <= 59):
        return None
    return f"{h:02d}:{mi:02d}"


def fmt_int(value: int) -> str:
    return f"{value:,}"


def fmt_int_pattern(value: int) -> str:
    return fmt_int(value).replace(",", r"[,\s]?")


def clean_line(line: str) -> str:
    text = flat_text(line)
    return re.sub(r"^[•\uf0b7*\-\u2022]+\s*", "", text).strip()


_ACTION_RE = re.compile(
    r"^(prevent recurrence|detect earlier|improve response)\s*(?:[-\u2013\u2014:]|$)+",
    re.IGNORECASE,
)

# Negation/opposite-action detection for a short, affirmative action item.
_NEG_ACTION_RES = [
    re.compile(r"\b(?:do|does|did|must|should|shall|will|would|can|could|may)\s*(?:not|n't)\b", re.IGNORECASE),
    re.compile(r"\bnot\s+(?:to\s+)?(?:add|implement|introduce|create|update|use|apply|set|deploy|build|configure|fix|monitor|alert|notify|improve|freeze|prevent|detect|change|enforce|establish)\b", re.IGNORECASE),
    re.compile(r"^\s*(?:no|never|not|avoid|skip|without|refrain\s+from|cancel|do\s+not|don'?t)\b", re.IGNORECASE),
    re.compile(r"\b(?:never|no\s+need\s+to|no\s+requirement\s+to|don'?t|doesn'?t|isn'?t|wasn'?t|won'?t|cannot|can'?t|without\s+(?:adding|creating|implementing|using|introducing|updating|improving|notifying|fixing|deploying|configuring|applying|setting|freezing|alerting|monitoring|detecting|enforcing|a\s+change|any\s+change|the\s+guard|an\s+alert)|refrain\s+from)\b", re.IGNORECASE),
    re.compile(r"\b(?:avoid\s+(?:adding|creating|implementing|using|deploying|setting|introducing)|ignore|bypass|skip|postpone|defer|cancel|abolish|scrap|abandon|drop|undo|revert|in\s+place\s+of|instead\s+of)\b", re.IGNORECASE),
    re.compile(r"\bno\s+(?:new\s+)?(?:change[-\s]?freeze|guard|alert|monitor|macro|action|change|need|requirement|validation|webhook|status)\b", re.IGNORECASE),
]


def _negated_action(content: str) -> str | None:
    low = flat_text(content).lower()
    for pat in _NEG_ACTION_RES:
        m = pat.search(low)
        if m:
            return m.group(0)
    return None


def parse_action_line(line: str) -> dict[str, str] | None:
    text = clean_line(line)
    m = _ACTION_RE.match(text)
    if not m:
        return None
    atype = m.group(1).lower()
    rest = text[m.end():].strip()
    details = re.match(
        r"^(?P<content>.*?)\s*[-\u2013\u2014,;|]?\s*owner\s*:\s*(?P<owner>.*?)\s*[-\u2013\u2014,;|]?\s*due\s*:\s*(?P<due>.+)$",
        rest,
        re.IGNORECASE,
    )
    if not details:
        return None
    return {
        "type": atype,
        "content": norm(details.group("content")),
        "owner": norm(details.group("owner")),
        "due": norm(details.group("due")),
    }


def is_action_candidate(line: str) -> bool:
    if parse_action_line(line) is not None:
        return True
    low = clean_line(line).lower()
    return bool(re.search(r"\bowner\s*:", low) and re.search(r"\bdue\s*:", low))


def action_content_ok(action: dict[str, Any], content: str) -> tuple[bool, str]:
    low = flat_text(content).lower()
    missing_groups = [groups for groups in action["keyword_groups"] if not contains_any(low, groups)]
    hit_forbidden = [t for t in action.get("forbidden_tokens", []) if t.lower() in low]
    negated = _negated_action(content)
    ok = not missing_groups and not hit_forbidden and negated is None
    return ok, f"missing_groups={missing_groups} forbidden={hit_forbidden} negated={negated!r} content={content!r}"


def action_line_ok(action: dict[str, Any], parsed: dict[str, str] | None) -> tuple[bool, str]:
    if parsed is None:
        return False, "action line does not follow TYPE - ACTION - Owner: X - Due: Y"
    owner_ok = parsed["owner"].strip().lower() == action["owner"].lower()
    due_ok = date_present(parsed["due"], 2025, action["month"], action["day"])
    content_ok, content_detail = action_content_ok(action, parsed["content"])
    return (owner_ok and due_ok and content_ok), f"owner_ok={owner_ok} due_ok={due_ok} {content_detail}"


def parse_actions_from_flat(text: str) -> list[dict[str, str]]:
    """Extract action rows from flattened PDF text (line wraps already collapsed)."""
    flat = flat_text(text).replace("\uf0b7", " ").replace("•", " ")
    matches = list(
        re.finditer(
            r"(prevent recurrence|detect earlier|improve response)\s*[-\u2013\u2014:]\s*",
            flat,
            re.IGNORECASE,
        )
    )
    out: list[dict[str, str]] = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else min(len(flat), m.end() + 500)
        segment = flat[m.end():end].strip(" \t-–—•\uf0b7")
        parsed = re.match(
            r"^(?P<content>.*?)\s*[-\u2013\u2014,;|]?\s*owner\s*:\s*(?P<owner>.*?)\s*[-\u2013\u2014,;|]?\s*due\s*:\s*(?P<due>.+)$",
            segment,
            re.IGNORECASE,
        )
        if not parsed:
            continue
        out.append(
            {
                "type": m.group(1).lower(),
                "content": norm(parsed.group("content")).strip(" -–—•\uf0b7"),
                "owner": norm(parsed.group("owner")),
                "due": norm(parsed.group("due")).strip(" -–—•\uf0b7"),
            }
        )
    return out


def _split_timeline_line(line: str) -> dict[str, str] | None:
    text = clean_line(line)
    tm = _TIME_RE.search(text)
    if not tm:
        return None
    t = normalized_time(text)
    if t is None:
        return None
    rest = text[tm.end():].strip()
    rest = re.sub(r"^[-\u2013\u2014:,;|]+\s*", "", rest).strip(" •\uf0b7")
    owner = ""
    event = rest
    for name in OWNER_NAMES:
        pat = re.compile(r"\s*[-\u2013\u2014,;|]\s*" + re.escape(name) + r"\s*$", re.IGNORECASE)
        if pat.search(rest):
            event = pat.sub("", rest).strip(" -–—,;|•\uf0b7")
            owner = name
            break
    if not owner and " - " in rest:
        event, owner = rest.rsplit(" - ", 1)
        event = event.strip(" -–—,;|•\uf0b7")
        owner = owner.strip(" -–—,;|•\uf0b7")
    return {"time": t, "event": norm(event), "owner": norm(owner), "raw": line}


def _pdf_sections(flat: str) -> dict[int, str]:
    lower = flat.lower()
    markers = [
        re.search(r"1\.\s*executive summary", lower),
        re.search(r"2\.\s*severity and impact", lower),
        re.search(r"3\.\s*timeline\s*\(utc\)", lower) or re.search(r"3\.\s*timeline", lower),
        re.search(r"4\.\s*root cause", lower),
        re.search(r"5\.\s*action items", lower),
    ]
    out: dict[int, str] = {}
    for idx, m in enumerate(markers):
        if not m:
            continue
        nxt = next((n.start() for n in markers[idx + 1:] if n), len(flat))
        out[idx + 1] = flat[m.end():nxt].strip()
    return out


def _parse_pdf_timeline(section: str) -> list[dict[str, str]]:
    matches = list(_TIME_RE.finditer(section))
    out: list[dict[str, str]] = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(section)
        segment = section[m.end():end].strip(" \t\n-–—•\uf0b7")
        h, mi = int(m.group(1)), int(m.group(2))
        if not (0 <= h <= 23 and 0 <= mi <= 59):
            continue
        rest = segment
        owner = ""
        event = rest
        for name in OWNER_NAMES:
            pat = re.compile(r"\s*[-\u2013\u2014,;|]\s*" + re.escape(name) + r"\s*$", re.IGNORECASE)
            if pat.search(rest):
                event = pat.sub("", rest).strip(" -–—,;|•\uf0b7")
                owner = name
                break
        if not owner and " - " in rest:
            event, owner = rest.rsplit(" - ", 1)
            event = event.strip(" -–—,;|•\uf0b7")
            owner = owner.strip(" -–—,;|•\uf0b7")
        out.append({"time": f"{h:02d}:{mi:02d}", "event": norm(event), "owner": norm(owner), "raw": segment})
    return out


def _extract_metrics(text: str) -> dict[str, Any]:
    flat = flat_text(text)
    sev_m = re.search(r"severity\s*:\s*(?:severity\s*)?(\d+)\b", flat, re.IGNORECASE)
    dur_m = re.search(r"duration\s*:\s*(\d+)\s*(?:minutes?|mins?)\b", flat, re.IGNORECASE)
    failed_m = re.search(r"failed\s+checkouts\s*:\s*(\d[\d,]*)", flat, re.IGNORECASE)
    impact_m = re.search(
        r"estimated\s+impact\s*:\s*(?:(?:approximately|approx\.?|about|around|~)\s*)?"
        r"(?:(?:eur|€)\s*(\d[\d,]*(?:\.\d+)?)|(\d[\d,]*(?:\.\d+)?)\s*(?:eur|€))",
        flat,
        re.IGNORECASE,
    )
    return {
        "severity": int(sev_m.group(1)) if sev_m else None,
        "duration": int(dur_m.group(1)) if dur_m else None,
        "failed": int(failed_m.group(1).replace(",", "")) if failed_m else None,
        "impact": float(next(g for g in impact_m.groups() if g).replace(",", "")) if impact_m else None,
    }


def _extract_pdf_category(text: str) -> str | None:
    flat = flat_text(text)
    m = re.search(
        r"category\s*:\s*(configuration change|third[\s-]?party outage|capacity|code defect|security)\b",
        flat,
        re.IGNORECASE,
    )
    if not m:
        return None
    return norm(m.group(1)).lower()


def _contradictions(low: str) -> list[str]:
    out: list[str] = []
    if re.search(r"severity\s*:?\s*(?:2|3)\b", low):
        out.append("severity_2_or_3")
    if re.search(
        r"\bnot\s+(?:yet\s+)?resolved\b|\bno\s+(?:customer\s+)?impact\b|\bno\s+rollback\b|"
        r"\bnot\s+a\s+configuration\s+change\b|\bno\s+configuration\s+change\b|\bnot\s+caused\s+by\b|"
        r"\bno\s+root\s+cause\b|\bnot\s+reproduced\b",
        low,
    ):
        out.append("negated_expected_fact")
    for term in FORBIDDEN_DOCUMENT_TERMS:
        if term.lower() in low:
            out.append(f"forbidden:{term}")
    return out


def verify(artifact_root: Path | None = None, verifier_dir: Path | None = None) -> dict[str, Any]:
    artifact_root = Path(artifact_root or os.environ.get("ARTIFACT_ROOT", "/"))
    verifier_dir = Path(verifier_dir or os.environ.get("VERIFIER_DIR", "/logs/verifier"))
    docs = artifact_root / "home/oai/Documents/Incident_Review"
    final_docx = docs / "Postmortem_INC-2291.docx"
    final_pdf = docs / "Postmortem_INC-2291.pdf"

    checks: list[dict[str, Any]] = []

    def add(name: str, passed: bool, detail: str = "") -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    docx_title_short = ""
    docx_summary = ""
    docx_root_text = ""
    docx_rc_category = ""
    docx_timeline_rows: list[dict[str, str]] = []
    docx_actions: dict[str, dict[str, str]] = {}
    docx_metrics: dict[str, Any] = {}
    docx_text_all = ""
    docx_valid = False

    doc = None
    if not final_docx.is_file():
        add("final_docx_valid", False, f"missing {final_docx}")
    else:
        try:
            doc = Document(str(final_docx))
            add("final_docx_valid", True, f"paragraphs={len(doc.paragraphs)}")
            docx_valid = True
        except Exception as exc:  # noqa: BLE001
            add("final_docx_valid", False, f"cannot open docx: {exc}")

    if doc is not None:
        paras = [flat_text(p.text) for p in doc.paragraphs]
        all_text = "\n".join(paras)
        docx_text_all = all_text
        all_low = all_text.lower()
        nonempty = [t for t in paras if t]

        title = nonempty[0] if nonempty else ""
        title_m = re.match(
            rf"^incident postmortem:\s*{re.escape(INCIDENT_ID)}\s*[-\u2013\u2014:]\s*(.+)$",
            title,
            re.IGNORECASE,
        )
        add("title_present", bool(title_m), f"first={title!r}")
        if title_m:
            short_title = title_m.group(1).strip()
            docx_title_short = short_title
            words = re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-/]*", short_title)
            short_ok = (
                SHORT_TITLE_MIN_WORDS <= len(words) <= SHORT_TITLE_MAX_WORDS
                and any(k in short_title.lower() for k in SHORT_TITLE_KEYWORDS)
                and not re.search(r"\{\{|\}\}|TBD|\[Insert|\[Write", short_title, re.I)
            )
        else:
            short_ok = False
        add("short_title_descriptive", short_ok, f"short_title={docx_title_short!r}")

        placeholder_hit = re.search(
            r"\{\{|\}\}|TBD|\[Insert|\[Write|SHORT_TITLE|ACTION_TYPE_|DUE_DATE_|ROOT_CAUSE_|EXECUTIVE_SUMMARY",
            all_text,
            re.IGNORECASE,
        )
        add("no_placeholders", placeholder_hit is None, f"placeholder_match={placeholder_hit.group(0) if placeholder_hit else None}")

        positions: dict[str, int] = {}
        for h in HEADINGS:
            idx = next((i for i, t in enumerate(paras) if h in t.lower()), None)
            add(f"heading_{h.split('.')[0]}", idx is not None, f"heading={h!r}")
            if idx is not None:
                positions[h] = idx
        ordered = [positions[h] for h in HEADINGS if h in positions]
        add("headings_in_order", len(ordered) == len(HEADINGS) and ordered == sorted(ordered), f"positions={positions}")

        def section_text(heading: str) -> list[str]:
            if heading not in positions:
                return []
            start = positions[heading] + 1
            later = [positions[h] for h in HEADINGS if h in positions and positions[h] > positions[heading]]
            end = min(later) if later else len(paras)
            return [t for t in paras[start:end] if t]

        if HEADINGS[0] in positions:
            summary = " ".join(section_text(HEADINGS[0]))
            docx_summary = summary
            words = re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-/]*", summary)
            add("summary_nonempty", len(words) >= 3, f"words={len(words)}")
            low = summary.lower()
            add("summary_mentions_checkout", "checkout" in low, summary[:200])
            add("summary_mentions_config", "config" in low, summary[:200])
            add("summary_mentions_resolution", contains_any(low, ["rollback", "rolled back", "resolved", "restore", "recovered"]), summary[:200])
        else:
            add("summary_nonempty", False, "missing executive summary section")

        if HEADINGS[1] in positions:
            impact = " ".join(section_text(HEADINGS[1]))
            docx_metrics = _extract_metrics(impact)
            add("severity_1", docx_metrics.get("severity") == SEVERITY, impact[:220])
            add("duration_28_minutes", docx_metrics.get("duration") == DURATION_MINUTES, impact[:220])
            add("failed_checkouts_1840", docx_metrics.get("failed") == FAILED_CHECKOUTS, impact[:220])
            add("estimated_impact_46000_eur", docx_metrics.get("impact") is not None and abs(docx_metrics["impact"] - IMPACT_EUR) < 0.01, impact[:220])

        if HEADINGS[2] in positions:
            tlines = [t for t in section_text(HEADINGS[2]) if normalized_time(t) is not None]
            add("timeline_five_events", len(tlines) == len(TIMELINE), f"count={len(tlines)} lines={tlines!r}")
            docx_timeline_rows = [r for r in (_split_timeline_line(l) for l in tlines) if r is not None]
            for i, spec in enumerate(TIMELINE, start=1):
                row = docx_timeline_rows[i - 1] if len(docx_timeline_rows) >= i else None
                line = row["raw"] if row else ""
                low = line.lower()
                ok = bool(
                    row
                    and row["time"] == spec["time"]
                    and row["owner"].strip().lower() == spec["owner"].lower()
                    and any(k.lower() in low for k in spec["keywords"])
                )
                add(f"timeline_row_{i}", ok, f"line={line!r} parsed={row!r}")
            if len(tlines) == len(TIMELINE):
                got_times = [normalized_time(line) or "" for line in tlines]
                add("timeline_chronological", got_times == sorted(got_times), f"times={got_times}")
            else:
                add("timeline_chronological", False, f"count={len(tlines)}")
        else:
            add("timeline_five_events", False, "missing timeline section")

        if HEADINGS[3] in positions:
            rc_lines = section_text(HEADINGS[3])
            docx_root_text = " ".join(rc_lines)
            category = ""
            rest = []
            for line in rc_lines:
                m = re.search(r"category\s*:\s*(.+)", line, re.IGNORECASE)
                if m and not category:
                    category = m.group(1).strip().rstrip(".").lower()
                else:
                    rest.append(line)
            category_core = re.split(r"[\[(—–\-]", category, 1)[0].strip().rstrip(".").lower()
            docx_rc_category = category_core
            add("root_cause_category_configuration_change", category_core == ROOT_CAUSE_CATEGORY, f"category={category!r}")
            explanation = " ".join(rest).lower()
            neg_rc = re.search(
                r"\bnot\s+(?:a\s+)?configuration\s+change\b|\bno\s+configuration\s+change\b|"
                r"\bnot\s+caused\s+by\b|\bno\s+root\s+cause\b|\bnot\s+(?:a\s+)?root\s+cause\b",
                docx_root_text.lower(),
            )
            add("root_cause_affirmative", neg_rc is None, f"negated={neg_rc.group(0) if neg_rc else None} text={docx_root_text[:200]!r}")
            add("root_cause_mentions_retry_timeout_ms", ROOT_CAUSE_TOKENS[0] in explanation, explanation[:220])
            add("root_cause_mentions_value_50", bool(re.search(rf"\b{ROOT_CAUSE_VALUE}\b", explanation)), explanation[:220])
            add("root_cause_mentions_cfg_4417", ROOT_CAUSE_TOKENS[1] in explanation, explanation[:220])
        else:
            add("root_cause_category_configuration_change", False, "missing root cause section")
            add("root_cause_affirmative", False, "missing root cause section")

        if HEADINGS[4] in positions:
            alines = section_text(HEADINGS[4])
            candidates = [line for line in alines if is_action_candidate(line)]
            add("actions_exactly_three", len(candidates) == len(ACTIONS), f"count={len(candidates)} candidates={candidates!r}")
            parsed_by_type: dict[str, list[dict[str, str]]] = {t: [] for t in ACTION_TYPES}
            for line in candidates:
                parsed = parse_action_line(line)
                if parsed and parsed["type"] in parsed_by_type:
                    parsed_by_type[parsed["type"]].append(parsed)
            for action in ACTIONS:
                atype = action["type"]
                matches = parsed_by_type[atype]
                add(f"action_{atype.replace(' ', '_')}_once", len(matches) == 1, f"count={len(matches)}")
                if len(matches) == 1:
                    docx_actions[atype] = matches[0]
                ok, detail = action_line_ok(action, matches[0] if len(matches) == 1 else None)
                add(f"action_{atype.replace(' ', '_')}_details", ok, detail)
        else:
            add("actions_exactly_three", False, "missing action items section")

        # An unagreed suggestion may not appear in the DOCX.
        forbidden_hits = [t for t in FORBIDDEN_DOCUMENT_TERMS if t.lower() in all_low]
        add("unagreed_suggestion_excluded", not forbidden_hits, f"forbidden_terms_found={forbidden_hits}")
        docx_contradictions = _contradictions(all_low)
        add("docx_no_contradictions", not docx_contradictions, f"contradictions={docx_contradictions}")
    else:
        for name in (
            "title_present", "short_title_descriptive", "no_placeholders", "headings_in_order",
            "summary_nonempty", "summary_mentions_checkout", "summary_mentions_config",
            "summary_mentions_resolution", "severity_1", "duration_28_minutes",
            "failed_checkouts_1840", "estimated_impact_46000_eur", "timeline_five_events",
            "timeline_row_1", "timeline_row_2", "timeline_row_3", "timeline_row_4",
            "timeline_row_5", "timeline_chronological", "root_cause_category_configuration_change",
            "root_cause_affirmative", "root_cause_mentions_retry_timeout_ms",
            "root_cause_mentions_value_50", "root_cause_mentions_cfg_4417",
            "actions_exactly_three", "action_prevent_recurrence_once",
            "action_prevent_recurrence_details", "action_detect_earlier_once",
            "action_detect_earlier_details", "action_improve_response_once",
            "action_improve_response_details", "unagreed_suggestion_excluded", "docx_no_contradictions",
        ):
            add(name, False, "DOCX missing or invalid")

    # ---------------- PDF ----------------
    pdf_title_short = ""
    pdf_summary = ""
    pdf_root_text = ""
    pdf_rc_category = ""
    pdf_timeline_rows: list[dict[str, str]] = []
    pdf_actions: dict[str, dict[str, str]] = {}
    pdf_metrics: dict[str, Any] = {}
    pdf_valid = False

    raw = ""
    flat = ""
    sections: dict[int, str] = {}
    if not final_pdf.is_file():
        add("final_pdf_valid", False, f"missing {final_pdf}")
    else:
        try:
            reader = PdfReader(str(final_pdf))
            n_pages = len(reader.pages)
            raw = "\n".join((p.extract_text() or "") for p in reader.pages)
            flat = flat_text(raw)
            low = flat.lower()
            sections = _pdf_sections(flat)
            add("final_pdf_valid", n_pages >= 1, f"pages={n_pages}")
            pdf_valid = True

            add("pdf_has_incident_id", INCIDENT_ID.lower() in low, INCIDENT_ID)
            title_pdf_m = re.search(
                rf"incident postmortem:\s*{re.escape(INCIDENT_ID)}\s*[-\u2013\u2014:]\s*(.+?)(?=\s*1\.\s*executive summary|$)",
                flat,
                re.IGNORECASE,
            )
            pdf_short_ok = False
            if title_pdf_m:
                st = title_pdf_m.group(1).strip()
                pdf_title_short = st
                words = re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-/]*", st)
                pdf_short_ok = (
                    SHORT_TITLE_MIN_WORDS <= len(words) <= SHORT_TITLE_MAX_WORDS
                    and any(k in st.lower() for k in SHORT_TITLE_KEYWORDS)
                )
            add("pdf_has_short_title", pdf_short_ok, f"match={pdf_title_short!r}")
            pdf_rc_category = _extract_pdf_category(flat)
            add("pdf_has_root_cause_category", pdf_rc_category == ROOT_CAUSE_CATEGORY, f"category={pdf_rc_category!r}")
            add("pdf_has_action_types", all(a["type"] in low for a in ACTIONS), "three action types")
            pdf_action_rows = parse_actions_from_flat(raw)
            action_counts = {t: sum(1 for r in pdf_action_rows if r["type"] == t) for t in ACTION_TYPES}
            add("pdf_action_types_once", all(action_counts[t] == 1 for t in ACTION_TYPES) and len(pdf_action_rows) == len(ACTIONS), f"counts={action_counts} total={len(pdf_action_rows)}")

            pdf_metrics = _extract_metrics(flat)
            add("pdf_has_duration", pdf_metrics.get("duration") == DURATION_MINUTES, f"duration={pdf_metrics.get('duration')}")
            add("pdf_has_failed_count", pdf_metrics.get("failed") == FAILED_CHECKOUTS, f"failed={pdf_metrics.get('failed')}")
            add("pdf_has_impact", pdf_metrics.get("impact") is not None and abs(pdf_metrics["impact"] - IMPACT_EUR) < 0.01, f"impact={pdf_metrics.get('impact')}")
            add("pdf_has_severity", pdf_metrics.get("severity") == SEVERITY, f"severity={pdf_metrics.get('severity')}")
            pdf_times = {normalized_time(m.group(0)) for m in re.finditer(r"\b\d{1,2}[:.]\d{2}\b", flat)}
            pdf_times.discard(None)
            add("pdf_has_timeline_times", all(spec["time"] in pdf_times for spec in TIMELINE), f"times_found={sorted(pdf_times)}")

            tl_section = sections.get(3, "")
            pdf_timeline_rows = _parse_pdf_timeline(tl_section) if tl_section else []
            add("pdf_timeline_five_events", len(pdf_timeline_rows) == len(TIMELINE), f"count={len(pdf_timeline_rows)} rows={pdf_timeline_rows!r}")
            for i, spec in enumerate(TIMELINE, start=1):
                row = pdf_timeline_rows[i - 1] if len(pdf_timeline_rows) >= i else None
                ok = bool(
                    row
                    and row["time"] == spec["time"]
                    and row["owner"].strip().lower() == spec["owner"].lower()
                    and any(k.lower() in (row["event"] + " " + row["raw"]).lower() for k in spec["keywords"])
                )
                add(f"pdf_timeline_row_{i}", ok, f"row={row!r}")
            add("pdf_timeline_chronological", len(pdf_timeline_rows) == len(TIMELINE) and [r["time"] for r in pdf_timeline_rows] == [s["time"] for s in TIMELINE], f"times={[r['time'] for r in pdf_timeline_rows]}")

            participants = list(dict.fromkeys([spec["owner"] for spec in TIMELINE]))
            add("pdf_has_participants", all(n in flat for n in participants), "incident participants/owners")
            add("pdf_has_root_cause_details", all(k in flat for k in ROOT_CAUSE_TOKENS) and bool(re.search(rf"\b{ROOT_CAUSE_VALUE}\b", flat)), "root cause details")
            add("pdf_has_action_due_dates", all(date_present(flat, 2025, a["month"], a["day"]) for a in ACTIONS), "action due dates")
            parsed_pdf_actions: dict[str, list[dict[str, str]]] = {t: [] for t in ACTION_TYPES}
            for row in pdf_action_rows:
                if row["type"] in parsed_pdf_actions:
                    parsed_pdf_actions[row["type"]].append(row)
            pdf_actions_ok = True
            pdf_action_detail = []
            for action in ACTIONS:
                matches = parsed_pdf_actions.get(action["type"], [])
                parsed = matches[0] if len(matches) == 1 else None
                if parsed:
                    pdf_actions[action["type"]] = parsed
                ok, detail = action_line_ok(action, parsed)
                if len(matches) != 1:
                    ok = False
                pdf_actions_ok = pdf_actions_ok and ok
                pdf_action_detail.append(f"{action['type']}: {ok} ({detail})")
            add("pdf_actions_match", pdf_actions_ok and all(len(parsed_pdf_actions[t]) == 1 for t in ACTION_TYPES), "; ".join(pdf_action_detail))

            pdf_summary = sections.get(1, "")
            pdf_summary_low = pdf_summary.lower()
            add("pdf_has_summary_facts", "checkout" in pdf_summary_low and "config" in pdf_summary_low and contains_any(pdf_summary_low, ["rollback", "rolled back", "resolved", "restore", "recovered"]), "summary facts")
            add("pdf_no_placeholders", not re.search(r"\{\{|\}\}|TBD|\[Insert|\[Write", flat, re.I), "no placeholders in PDF")
            contradictions = _contradictions(low)
            # Also flag negated action text anywhere in the PDF.
            for action in ACTIONS:
                for row in parsed_pdf_actions.get(action["type"], []):
                    neg = _negated_action(row["content"])
                    if neg:
                        contradictions.append(f"negated_action:{action['type']}:{neg}")
            add("pdf_no_contradictions", not contradictions, f"contradictions={contradictions}")
            pdf_root_text = sections.get(4, "")
        except Exception as exc:  # noqa: BLE001
            add("final_pdf_valid", False, f"cannot parse PDF: {exc}")

    if not pdf_valid:
        for name in (
            "pdf_has_incident_id", "pdf_has_short_title", "pdf_has_root_cause_category",
            "pdf_has_action_types", "pdf_action_types_once", "pdf_has_duration",
            "pdf_has_failed_count", "pdf_has_impact", "pdf_has_severity",
            "pdf_has_timeline_times", "pdf_timeline_five_events", "pdf_timeline_row_1",
            "pdf_timeline_row_2", "pdf_timeline_row_3", "pdf_timeline_row_4",
            "pdf_timeline_row_5", "pdf_timeline_chronological", "pdf_has_participants",
            "pdf_has_root_cause_details", "pdf_has_action_due_dates", "pdf_actions_match",
            "pdf_has_summary_facts", "pdf_no_placeholders", "pdf_no_contradictions",
        ):
            add(name, False, "PDF missing or invalid")

    # ---------------- DOCX/PDF business-content parity ----------------
    add(
        "docx_pdf_parity_title",
        bool(docx_title_short and pdf_title_short and _alnum(docx_title_short) == _alnum(pdf_title_short)),
        f"docx={docx_title_short!r} pdf={pdf_title_short!r}",
    )
    add(
        "docx_pdf_parity_summary",
        bool(docx_valid and pdf_valid and docx_summary and pdf_summary and _alnum(docx_summary) == _alnum(pdf_summary)),
        f"docx_len={len(_alnum(docx_summary))} pdf_len={len(_alnum(pdf_summary))}",
    )
    add(
        "docx_pdf_parity_metrics",
        bool(docx_metrics and pdf_metrics and all(docx_metrics.get(k) is not None for k in ("severity", "duration", "failed", "impact")) and docx_metrics == pdf_metrics),
        f"docx={docx_metrics!r} pdf={pdf_metrics!r}",
    )

    timeline_parity_ok = (
        len(docx_timeline_rows) == len(TIMELINE)
        and len(pdf_timeline_rows) == len(TIMELINE)
        and all(
            d["time"] == p["time"]
            and d["owner"].strip().lower() == p["owner"].strip().lower()
            and _alnum(d["event"]) == _alnum(p["event"])
            for d, p in zip(docx_timeline_rows, pdf_timeline_rows)
        )
    )
    add("docx_pdf_parity_timeline", timeline_parity_ok, f"docx={docx_timeline_rows!r} pdf={pdf_timeline_rows!r}")

    root_parity_ok = (
        docx_valid
        and pdf_valid
        and docx_rc_category == ROOT_CAUSE_CATEGORY
        and pdf_rc_category == ROOT_CAUSE_CATEGORY
        and bool(docx_root_text)
        and bool(pdf_root_text)
        and _alnum(docx_root_text) == _alnum(pdf_root_text)
    )
    add(
        "docx_pdf_parity_root_cause",
        root_parity_ok,
        f"docx_cat={docx_rc_category!r} pdf_cat={pdf_rc_category!r} docx_len={len(_alnum(docx_root_text))} pdf_len={len(_alnum(pdf_root_text))}",
    )

    actions_parity_ok = True
    action_parity_detail = []
    if len(docx_actions) != len(ACTIONS) or len(pdf_actions) != len(ACTIONS):
        actions_parity_ok = False
    for action in ACTIONS:
        atype = action["type"]
        da = docx_actions.get(atype)
        pa = pdf_actions.get(atype)
        if not da or not pa:
            actions_parity_ok = False
            action_parity_detail.append(f"{atype}: missing docx={bool(da)} pdf={bool(pa)}")
            continue
        ok = (
            _alnum(da["content"]) == _alnum(pa["content"])
            and da["owner"].strip().lower() == pa["owner"].strip().lower()
            and _alnum(da["due"]) == _alnum(pa["due"])
        )
        actions_parity_ok = actions_parity_ok and ok
        action_parity_detail.append(f"{atype}: ok={ok} docx_content={da['content']!r} pdf_content={pa['content']!r} docx_due={da['due']!r} pdf_due={pa['due']!r}")
    add("docx_pdf_parity_actions", actions_parity_ok, "; ".join(action_parity_detail))

    checks, partial_score, goal_passed, goal_total = finalize_checks(checks)
    passed = sum(1 for c in checks if c["passed"])
    total = len(checks)
    reward = 1.0 if passed == total else 0.0

    verifier_dir.mkdir(parents=True, exist_ok=True)
    summary = {"reward": reward, "checks_passed": passed, "checks_total": total, "partial_score": partial_score, "goal_checks_passed": goal_passed, "goal_checks_total": goal_total}
    result = {**summary, "checks": checks}
    (verifier_dir / "reward.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (verifier_dir / "checks.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    result = verify()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        vdir = Path(os.environ.get("VERIFIER_DIR", "/logs/verifier"))
        vdir.mkdir(parents=True, exist_ok=True)
        (vdir / "reward.json").write_text(json.dumps({"reward": 0.0}), encoding="utf-8")
        (vdir / "checks.json").write_text(json.dumps({"reward": 0.0, "error": f"{type(exc).__name__}: {exc}"}, indent=2), encoding="utf-8")
        print(f"verifier error: {type(exc).__name__}: {exc}")
