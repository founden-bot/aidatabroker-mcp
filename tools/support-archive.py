#!/usr/bin/env python3
"""AIData.Broker local Vertical SaaS & Customer Support Archive Checker.

Reads a local folder of helpdesk, CRM, ticket and runbook exports (Zendesk, Intercom,
Freshdesk, Help Scout, Jira Service Management, HubSpot Service Hub, Salesforce Service
Cloud, CSV/JSONL/MBOX/EML) on your own computer. Uses only the Python standard library,
opens no network connection, and writes nothing to disk.

Detects & inspects:
  - Support & workflow platforms (Zendesk, Intercom, Freshdesk, Help Scout, Jira, HubSpot, Salesforce)
  - Hard blockers: HIPAA/patient PHI markers, live API keys / bearer tokens / payment card digits, legal-hold/NDA queues
  - Customer PII (emails and phone numbers) needing consistent stand-in de-identification
  - Multi-year span, resolution/CSAT metadata, bot/auto-reply noise, linked engineering issues and paired KB runbooks
  - Prints a pre-filled AIData.Broker company records valuation link

Usage:
  python3 support-archive.py <folder> [--json] [--list <check-id>]
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

SHARED = json.loads(r"""
{
 "data_ext": [".json",".jsonl",".ndjson",".csv",".tsv",".mbox",".eml",".xml",".parquet"],
 "doc_ext": [".md",".txt",".html",".pdf",".docx",".rst"],
 "platform_re": "(zendesk|intercom|freshdesk|helpscout|help[- _]scout|jira|linear|hubspot|salesforce|service[- _]cloud|frontapp|kayako|gorgias|kustomer|servicenow)",
 "phi_re": "(?:^|[^a-z0-9])(hipaa|protected[- _]health|patient[- _]id|medical[- _]record|mrn\\b|icd[- _]?10|cpt[- _]?code|diagnosis|prescription|hl7|fhir|clinical[- _]note|dicom)(?=$|[^a-z0-9])",
 "secret_re": "(sk_live_[a-zA-Z0-9]{12,}|pk_live_[a-zA-Z0-9]{12,}|ghp_[a-zA-Z0-9]{20,}|AKIA[0-9A-Z]{16}|Bearer\\s+[a-zA-Z0-9._-]{20,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|\\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|3[47][0-9]{13})\\b)",
 "dpa_queue_re": "(?:^|[^a-z0-9])(legal[- _]hold|subpoena|fedramp|govcloud|customer[- _]nda|strict[- _]dpa|breach[- _]response|security[- _]incident|confidential[- _]client)(?=$|[^a-z0-9])",
 "escalation_re": "(jira|linear|github|gitlab|escalation|bug[- _]report|eng[- _]triage|slack[- _]thread|incident[- _]postmortem|PR#\\d+|[A-Z]{2,8}-\\d{2,6})",
 "kb_re": "(runbook|playbook|sop\\b|knowledge[- _]base|help[- _]center|help[- _]centre|macro|confluence|notion|troubleshooting|guide)",
 "bot_noise_re": "(auto[- ]?reply|out of office|mailer-daemon|no[- ]?reply@|delivery status notification|automated response|fin ai agent|intercom bot|zendesk answer bot)",
 "outcome_re": "(\"status\"\\s*:\\s*\"(?:solved|closed|resolved)\"|csat|satisfaction_rating|resolution_time|solved_at|closed_at|ticket_status|issue_category)",
 "email_re": "[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}",
 "phone_re": "(?:\\+?1[-.\\s]?)?\\(?\\d{3}\\)?[-.\\s]\\d{3}[-.\\s]\\d{4}"
}
""")

DATA_EXT = set(SHARED.get("data_ext", [".json", ".jsonl", ".ndjson", ".csv", ".tsv", ".mbox", ".eml", ".xml", ".parquet"]))
DOC_EXT = set(SHARED.get("doc_ext", [".md", ".txt", ".html", ".pdf", ".docx", ".rst"]))

PLATFORM_RE = re.compile(SHARED.get("platform_re", r"(zendesk|intercom|freshdesk|jira|hubspot|salesforce)"), re.IGNORECASE)
PHI_RE = re.compile(SHARED.get("phi_re", r"\bhipaa\b"), re.IGNORECASE)
SECRET_RE = re.compile(SHARED.get("secret_re", r"sk_live_[a-zA-Z0-9]{12,}"))
DPA_QUEUE_RE = re.compile(SHARED.get("dpa_queue_re", r"legal[- _]hold"), re.IGNORECASE)
ESCALATION_RE = re.compile(SHARED.get("escalation_re", r"jira|linear"), re.IGNORECASE)
KB_RE = re.compile(SHARED.get("kb_re", r"runbook|sop"), re.IGNORECASE)
BOT_NOISE_RE = re.compile(SHARED.get("bot_noise_re", r"auto[- ]?reply"), re.IGNORECASE)
OUTCOME_RE = re.compile(SHARED.get("outcome_re", r"csat|solved_at"), re.IGNORECASE)
EMAIL_RE = re.compile(SHARED.get("email_re", r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"))
PHONE_RE = re.compile(SHARED.get("phone_re", r"(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}"))
YEAR_RE = re.compile(r"\b(201[5-9]|202[0-6])\b")

PLATFORM_LABELS = [
    (re.compile(r"zendesk", re.I), "Zendesk"),
    (re.compile(r"intercom", re.I), "Intercom"),
    (re.compile(r"freshdesk", re.I), "Freshdesk"),
    (re.compile(r"help[- _]?scout", re.I), "Help Scout"),
    (re.compile(r"jira", re.I), "Jira Service Management"),
    (re.compile(r"linear", re.I), "Linear"),
    (re.compile(r"hubspot", re.I), "HubSpot Service Hub"),
    (re.compile(r"salesforce|service[- _]cloud", re.I), "Salesforce Service Cloud"),
    (re.compile(r"gorgias", re.I), "Gorgias"),
    (re.compile(r"servicenow", re.I), "ServiceNow"),
]

TEXT_EXT = {".json", ".jsonl", ".ndjson", ".csv", ".tsv", ".mbox", ".eml", ".xml", ".md", ".txt", ".html", ".rst"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".DS_Store", ".venv", "venv"}
BASE_URL = "https://aidata.broker"


def read_head_text(path: Path, max_bytes: int = 32768) -> str:
    try:
        with path.open("rb") as f:
            raw = f.read(max_bytes)
        if b"\x00" in raw[:512]:
            return ""
        return raw.decode("utf-8", errors="ignore")
    except OSError:
        return ""


def inspect_folder(root: Path):
    counts = {
        "total_files": 0,
        "structured_exports": 0,
        "kb_runbooks": 0,
        "escalation_linked": 0,
        "outcome_tagged": 0,
        "bot_noise_files": 0,
    }
    platforms = set()
    years = set()
    ext_counts = {}
    flagged = {
        "patient-phi": [],
        "credentials-pci": [],
        "dpa-restricted-queues": [],
        "customer-pii": [],
        "bot-noise": [],
    }

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fname in filenames:
            counts["total_files"] += 1
            p = Path(dirpath) / fname
            rel = os.path.relpath(p, root)
            ext = p.suffix.lower()
            low_rel = rel.lower()

            if ext:
                ext_counts[ext] = ext_counts.get(ext, 0) + 1

            if ext in DATA_EXT:
                counts["structured_exports"] += 1
            if KB_RE.search(low_rel):
                counts["kb_runbooks"] += 1

            phi_hit = bool(PHI_RE.search(low_rel))
            dpa_hit = bool(DPA_QUEUE_RE.search(low_rel))
            secret_hit = False
            pii_hit = False
            esc_hit = bool(ESCALATION_RE.search(low_rel))
            outcome_hit = False
            bot_hit = False

            head = read_head_text(p) if ext in TEXT_EXT else ""
            combined = f"{low_rel}\n{head}"

            for pre, label in PLATFORM_LABELS:
                if pre.search(combined):
                    platforms.add(label)

            if head:
                for y in YEAR_RE.findall(head):
                    years.add(int(y))
                if not phi_hit and PHI_RE.search(head):
                    phi_hit = True
                if SECRET_RE.search(head):
                    secret_hit = True
                if not dpa_hit and DPA_QUEUE_RE.search(head):
                    dpa_hit = True
                if EMAIL_RE.search(head) or PHONE_RE.search(head):
                    pii_hit = True
                if not esc_hit and ESCALATION_RE.search(head):
                    esc_hit = True
                if OUTCOME_RE.search(head):
                    outcome_hit = True
                if BOT_NOISE_RE.search(head):
                    bot_hit = True

            if esc_hit:
                counts["escalation_linked"] += 1
            if outcome_hit:
                counts["outcome_tagged"] += 1
            if bot_hit:
                counts["bot_noise_files"] += 1
                flagged["bot-noise"].append(rel)
            if phi_hit:
                flagged["patient-phi"].append(rel)
            if secret_hit:
                flagged["credentials-pci"].append(rel)
            if dpa_hit:
                flagged["dpa-restricted-queues"].append(rel)
            if pii_hit:
                flagged["customer-pii"].append(rel)

    sorted_years = sorted(years)
    year_span = (sorted_years[-1] - sorted_years[0] + 1) if len(sorted_years) >= 2 else len(sorted_years)

    blockers = []
    fix_first = []
    clean = []

    if flagged["patient-phi"]:
        blockers.append(("patient-phi", f"{len(flagged['patient-phi'])} file(s) matched HIPAA/patient PHI markers. Quarantine healthcare records and use {BASE_URL}/clinical-data."))
    else:
        clean.append("patient-phi")

    if flagged["credentials-pci"]:
        blockers.append(("credentials-pci", f"{len(flagged['credentials-pci'])} file(s) contain API keys, bearer tokens, private keys or payment card digits. Scrub secrets before sharing any sample."))
    else:
        clean.append("credentials-pci")

    if flagged["dpa-restricted-queues"]:
        blockers.append(("dpa-restricted-queues", f"{len(flagged['dpa-restricted-queues'])} file(s) matched legal-hold, FedRAMP, security-incident or strict-NDA queue markers. Exclude restricted queues."))
    else:
        clean.append("dpa-restricted-queues")

    if flagged["customer-pii"]:
        fix_first.append(("customer-pii", f"{len(flagged['customer-pii'])} file(s) contain raw email addresses or phone numbers. De-identify with consistent stand-ins at {BASE_URL}/tools/de-identify."))
    else:
        clean.append("customer-pii")

    if counts["bot_noise_files"] > 0 and counts["bot_noise_files"] >= max(1, counts["structured_exports"] // 2):
        fix_first.append(("human-multi-turn", f"{counts['bot_noise_files']} file(s) show automated/bot reply markers. Filter out auto-replies so multi-turn human resolutions stand out."))
    else:
        clean.append("human-multi-turn")

    if counts["outcome_tagged"] == 0:
        fix_first.append(("outcome-labels", "No structured status/CSAT/resolution outcome fields detected. Export full JSON/CSV metadata alongside ticket bodies."))
    else:
        clean.append("outcome-labels")

    if counts["escalation_linked"] == 0:
        fix_first.append(("engineering-escalations", "No Jira, Linear, GitHub or engineering-escalation links detected. Pairing linked bug/triage exports raises offers."))
    else:
        clean.append("engineering-escalations")

    if counts["kb_runbooks"] == 0:
        fix_first.append(("kb-runbooks", "No internal runbooks, SOPs or knowledge-base docs detected beside the tickets. Pairing internal policies raises value."))
    else:
        clean.append("kb-runbooks")

    if year_span < 2:
        fix_first.append(("multi-year-history", "Less than 2 distinct calendar years detected in exports. Multi-year production archives qualify for higher company-data offers."))
    else:
        clean.append("multi-year-history")

    valuation_url = f"{BASE_URL}/value?kind=records"
    return {
        "root": str(root),
        "platforms": sorted(platforms),
        "years_seen": sorted_years,
        "year_span": year_span,
        "counts": counts,
        "top_extensions": sorted(ext_counts.items(), key=lambda kv: -kv[1])[:12],
        "blockers": blockers,
        "fix_first": fix_first,
        "clean": clean,
        "flagged": {k: v[:200] for k, v in flagged.items()},
        "flagged_counts": {k: len(v) for k, v in flagged.items()},
        "valuation_url": valuation_url,
    }


def main():
    parser = argparse.ArgumentParser(description="Inspect a local Vertical SaaS or customer support ticket archive before commercial AI licensing.")
    parser.add_argument("folder", help="Path to the local support/CRM archive folder")
    parser.add_argument("--json", action="store_true", help="Print structured JSON summary")
    parser.add_argument("--list", metavar="CHECK", help="List file paths flagged for a check (patient-phi, credentials-pci, dpa-restricted-queues, customer-pii, bot-noise)")
    args = parser.parse_args()

    root = Path(args.folder).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        print(f"Folder not found: {root}", file=sys.stderr)
        sys.exit(2)

    report = inspect_folder(root)

    if args.list:
        paths = report["flagged"].get(args.list)
        if paths is None:
            print(f"Unknown --list check '{args.list}'. Choose from: {', '.join(report['flagged'].keys())}", file=sys.stderr)
            sys.exit(2)
        for p in paths:
            print(p)
        return

    if args.json:
        print(json.dumps(report, indent=2))
        return

    c = report["counts"]
    print(f"Detected support stack: {' + '.join(report['platforms']) if report['platforms'] else 'Generic ticket / CRM export'}")
    years_str = f"{report['years_seen'][0]}-{report['years_seen'][-1]} ({report['year_span']} yrs)" if report["years_seen"] else "not detected"
    print(
        f"Measured files: {c['structured_exports']:,} structured exports (.json/.jsonl/.csv/.mbox), "
        f"{c['kb_runbooks']:,} runbooks/SOPs, years seen: {years_str}"
    )
    print(
        f"Cross-system context: {c['escalation_linked']:,} files linked to engineering/escalations, "
        f"{c['outcome_tagged']:,} files with solved/CSAT outcome metadata"
    )

    if report["blockers"]:
        print("\nBLOCKERS (SETTLE BEFORE BUYER REVIEW)")
        for cid, msg in report["blockers"]:
            print(f"  [{cid}] {msg}")

    if report["fix_first"]:
        print("\nFIX FIRST (RAISES YOUR OFFER)")
        for cid, msg in report["fix_first"]:
            print(f"  [{cid}] {msg}")

    if report["clean"]:
        print(f"\nNothing flagged on: {', '.join(report['clean'])}.")

    print("\nCLEARANCE QUESTIONS ONLY YOU CAN CONFIRM")
    print("  [dpa-ownership] Do your terms of service and customer agreements permit licensing de-identified internal support workflows and company records?")

    print("\nNEXT STEP (opens AIData.Broker company operational records valuation with Support tickets selected)")
    print(f"  {report['valuation_url']}")


if __name__ == "__main__":
    main()
