#!/usr/bin/env python3
"""
Zero-dependency CLI to audit AI training & evaluation datasets for:
  - Commercial licensing rights (data licence vs code licence)
  - Upstream AI model-output restrictions (GPT, Claude, Gemini, Llama, Qwen, etc.)
  - California AB 2013 (Cal. Civ. Code 3111) and EU AI Act Art. 53(1)(d) summary fields

Keyless mode checks the public selection (134 widely used sets + 35 model-maker terms) via
https://aidata.broker/licensable-datasets/catalog.json.
Set AIDATA_BROKER_API_KEY to audit against all 785+ vetted datasets via
POST https://aidata.broker/api/datasets/compliance-check.

This tool reads published licence texts and model-maker terms. It is not legal advice.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re
import sys
import urllib.error
import urllib.request
from typing import Any

DEFAULT_BASE = "https://aidata.broker"
USER_AGENT = "ab2013-eu-ai-act-training-data-audit/1.0 (+https://github.com/founden-bot/ab2013-eu-ai-act-training-data-audit)"


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (text or "").lower())


def load_manifest(path: str) -> list[str]:
    items: list[str] = []
    with open(path, "r", encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            items.append(line)
    return items


def http_json(url: str, method: str = "GET", body: dict[str, Any] | None = None, api_key: str | None = None) -> dict[str, Any]:
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def match_public(asked: str, datasets: list[dict[str, Any]]) -> dict[str, Any] | None:
    q = asked.strip()
    ql = q.lower()
    qn = norm(q)
    # 1. Exact ID, Hugging Face repo slug, or URL match
    for ds in datasets:
        for field in (ds.get("id"), ds.get("set"), ds.get("name"), ds.get("source")):
            if isinstance(field, str) and field.strip().lower() == ql:
                return ds
    # 2. Tail of Hugging Face or GitHub URL (e.g. https://huggingface.co/datasets/org/repo -> org/repo)
    m = re.search(r"huggingface\.co/datasets/([^?#]+)", ql)
    if m:
        slug = m.group(1).strip("/")
        for ds in datasets:
            if isinstance(ds.get("set"), str) and ds["set"].strip().lower() == slug:
                return ds
    # 3. Normalized exact name / slug match
    for ds in datasets:
        for field in (ds.get("id"), ds.get("set"), ds.get("name")):
            if isinstance(field, str) and norm(field) == qn:
                return ds
    # 4. Short repo name match (org/name -> name)
    for ds in datasets:
        repo = ds.get("set") or ""
        short = repo.split("/")[-1] if "/" in repo else repo
        if short and norm(short) == qn:
            return ds
    return None


def audit_keyless(base: str, names: list[str]) -> dict[str, Any]:
    catalog = http_json(f"{base}/licensable-datasets/catalog.json")
    datasets = catalog.get("datasets") or []
    rows: list[dict[str, Any]] = []
    counts = {
        "asked": len(names),
        "matched_public": 0,
        "commercial_yes": 0,
        "commercial_conditions": 0,
        "commercial_paid": 0,
        "commercial_no": 0,
        "unstated": 0,
        "model_written": 0,
        "no_training_request": 0,
        "code_data_mismatch": 0,
        "not_in_public_selection": 0,
    }
    for asked in names:
        ds = match_public(asked, datasets)
        if not ds:
            counts["not_in_public_selection"] += 1
            rows.append({
                "asked": asked,
                "status": "not_in_public_selection",
                "name": None,
                "publisher": None,
                "commercial_use": "Not in public selection (check full 785-set catalog or internal records)",
                "commercial_use_code": "unmatched",
                "licence": None,
                "code_licence": None,
                "model_written_by": [],
                "model_output_alerts": [],
                "no_training_request": False,
                "cost": None,
                "record_url": f"{base}/licensable-datasets/documentation",
            })
            continue

        counts["matched_public"] += 1
        code = ds.get("commercial_use_code") or "unstated"
        if code == "yes":
            counts["commercial_yes"] += 1
        elif code == "conditions":
            counts["commercial_conditions"] += 1
        elif code == "paid":
            counts["commercial_paid"] += 1
        elif code == "no":
            counts["commercial_no"] += 1
        else:
            counts["unstated"] += 1

        models = ds.get("models_whose_output_it_holds") or []
        alerts = ds.get("model_output_terms") or []
        if models:
            counts["model_written"] += 1
        no_train = bool(ds.get("no_training_request"))
        if no_train:
            counts["no_training_request"] += 1
        code_lic = ds.get("code_licence")
        data_lic = ds.get("licence")
        if code_lic and code_lic != data_lic:
            counts["code_data_mismatch"] += 1

        rows.append({
            "asked": asked,
            "status": "matched",
            "name": ds.get("name"),
            "set": ds.get("set"),
            "publisher": ds.get("publisher"),
            "subject": ds.get("subject"),
            "used_for": ds.get("used_for"),
            "commercial_use": ds.get("commercial_use"),
            "commercial_use_code": code,
            "licence": data_lic,
            "code_licence": code_lic,
            "model_written_by": models,
            "model_output_alerts": alerts,
            "no_training_request": no_train,
            "cost": ds.get("cost"),
            "read_on": ds.get("read_on"),
            "source": ds.get("source"),
            "record_url": ds.get("record"),
        })

    return {
        "mode": "public_selection",
        "source": catalog.get("source", "AIData.Broker"),
        "read_on": catalog.get("read_on"),
        "sets_on_record": catalog.get("sets_on_record"),
        "sets_checked_in_mode": catalog.get("sets_in_this_file"),
        "scorecard": counts,
        "datasets": rows,
        "links": {
            "interactive_sheet": f"{base}/licensable-datasets/documentation",
            "model_output_terms": f"{base}/licensable-datasets/model-outputs",
            "full_catalogue_licence": f"{base}/datasets#licence",
            "aws_marketplace": "https://aws.amazon.com/marketplace/pp/prodview-2lgrrjyxpgpbw",
            "source_proprietary_data": f"{base}/acquire#request",
        },
        "note": "A reading of published licence texts and model-maker terms, not legal advice.",
    }


def audit_licensed(base: str, names: list[str], api_key: str) -> dict[str, Any]:
    res = http_json(f"{base}/api/datasets/compliance-check", method="POST", body={"datasets": names}, api_key=api_key)
    res["mode"] = "licensed_full_catalog"
    return res


def render_markdown(report: dict[str, Any]) -> str:
    mode = report.get("mode", "public_selection")
    sc = report.get("scorecard") or {}
    lines = [
        "# AI Training Data Compliance Audit (AB 2013 & EU AI Act Art. 53(1)(d))",
        "",
        f"- **Source**: {report.get('source', 'AIData.Broker')} (data read on `{report.get('read_on', 'current')}`)",
        f"- **Mode**: `{mode}` ({report.get('sets_checked_in_mode', report.get('sets_on_record', '?'))} sets checked out of {report.get('sets_on_record', '785')} on record)",
        "",
        "## Scorecard",
        "",
        "| Metric | Count |",
        "| --- | ---: |",
    ]
    for key, val in sc.items():
        if isinstance(val, (int, float)):
            lines.append(f"| {key.replace('_', ' ')} | {val} |")
    lines.extend([
        "",
        "## Dataset-by-Dataset Results",
        "",
        "| Asked | Matched Set | Commercial Use | Data Licence | Model Output / Alerts | Record |",
        "| --- | --- | --- | --- | --- | --- |",
    ])
    for row in report.get("datasets") or report.get("rows") or []:
        asked = str(row.get("asked") or "")
        matched = str(row.get("name") or "(unmatched)")
        use = str(row.get("commercial_use") or row.get("state") or "")
        lic = str(row.get("licence") or "Not stated")
        code_lic = row.get("code_licence")
        if code_lic and code_lic != lic:
            lic = f"{lic} (code: {code_lic})"
        models = row.get("model_written_by") or []
        alerts = row.get("model_output_alerts") or []
        no_train = row.get("no_training_request")
        flags = []
        if models:
            flags.append(f"Models: {', '.join(models[:3])}")
        if alerts:
            flags.append(f"{len(alerts)} maker restriction(s)")
        if no_train:
            flags.append("No-training request")
        flag_str = "; ".join(flags) if flags else "None flagged"
        url = row.get("record_url") or ""
        link = f"[details]({url})" if url else ""
        lines.append(f"| {asked} | {matched} | {use} | {lic} | {flag_str} | {link} |")

    links = report.get("links") or {}
    if links:
        lines.extend([
            "",
            "## Next Steps",
            "",
            f"- Interactive AB 2013 & EU AI Act browser sheet: {links.get('interactive_sheet')}",
            f"- Upstream GPT / Claude / Gemini / Llama output terms: {links.get('model_output_terms')}",
            f"- Unlock all {report.get('sets_on_record', 785)} vetted datasets + CI/CD API key: {links.get('full_catalogue_licence')} (or AWS Marketplace: {links.get('aws_marketplace')})",
            f"- Need rights-cleared proprietary data not on public hubs? Post a free buyer request: {links.get('source_proprietary_data')}",
        ])
    lines.extend(["", f"*{report.get('note', 'Not legal advice.')}*"])
    return "\n".join(lines) + "\n"


def render_csv(report: dict[str, Any]) -> str:
    buf = io.StringIO()
    cols = ["asked", "status", "name", "publisher", "commercial_use_code", "commercial_use", "licence", "code_licence", "no_training_request", "model_written_by", "cost", "record_url"]
    writer = csv.DictWriter(buf, fieldnames=cols)
    writer.writeheader()
    for row in report.get("datasets") or []:
        out = {k: row.get(k) for k in cols}
        if isinstance(out.get("model_written_by"), list):
            out["model_written_by"] = "; ".join(out["model_written_by"])
        writer.writerow(out)
    return buf.getvalue()


def should_fail(report: dict[str, Any], fail_on: list[str]) -> list[str]:
    reasons: list[str] = []
    if not fail_on:
        return reasons
    rows = report.get("datasets") or []
    for row in rows:
        code = row.get("commercial_use_code")
        name = row.get("asked")
        if "barred" in fail_on and code == "no":
            reasons.append(f"{name}: commercial use barred ({row.get('licence')})")
        if "unstated" in fail_on and code == "unstated":
            reasons.append(f"{name}: data licence not stated")
        if "no-training" in fail_on and row.get("no_training_request"):
            reasons.append(f"{name}: publisher requests no training")
        if "model-restricted" in fail_on and (row.get("model_output_alerts") or []):
            reasons.append(f"{name}: contains output from model maker with training restrictions")
    return reasons


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Audit AI training datasets for commercial licence rights, model-output restrictions, AB 2013, and EU AI Act Art. 53(1)(d)."
    )
    parser.add_argument("datasets", nargs="*", help="Dataset names or Hugging Face IDs (e.g. openai/gsm8k)")
    parser.add_argument("-i", "--input", help="Path to newline-delimited manifest file (comments with # ignored)")
    parser.add_argument("-f", "--format", choices=["markdown", "json", "csv"], default="markdown", help="Output format (default: markdown)")
    parser.add_argument("-o", "--out", help="Write report to a file in addition to stdout")
    parser.add_argument("--base-url", default=os.environ.get("AIDATA_BROKER_URL", DEFAULT_BASE), help="API base URL (default: https://aidata.broker)")
    parser.add_argument(
        "--fail-on",
        default="",
        help="Comma-separated failure gates for CI (barred,unstated,no-training,model-restricted)",
    )
    args = parser.parse_args(argv)

    names: list[str] = list(args.datasets)
    if args.input:
        names.extend(load_manifest(args.input))
    if not names:
        parser.error("Provide dataset names as arguments or via --input <manifest.txt>")

    base = args.base_url.rstrip("/")
    api_key = os.environ.get("AIDATA_BROKER_API_KEY", "").strip()
    try:
        report = audit_licensed(base, names, api_key) if api_key else audit_keyless(base, names)
    except urllib.error.HTTPError as exc:
        msg = exc.read().decode("utf-8", errors="replace")[:400]
        print(f"HTTP {exc.code} from {base}: {msg}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"Audit failed: {exc}", file=sys.stderr)
        return 2

    if args.format == "json":
        output = json.dumps(report, indent=2) + "\n"
    elif args.format == "csv":
        output = render_csv(report)
    else:
        output = render_markdown(report)

    sys.stdout.write(output)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(output)

    fail_modes = [x.strip() for x in args.fail_on.split(",") if x.strip()]
    failures = should_fail(report, fail_modes)
    if failures:
        print("\nCI compliance gate triggered:", file=sys.stderr)
        for item in failures:
            print(f"  - {item}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
