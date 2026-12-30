#!/usr/bin/env python3
"""
Pre-Licensing Dataset Purchase Qualification CLI for AIData.Broker.

Evaluates whether AIData.Broker's available, upfront-verified commercial supply fits a
buyer's concrete dataset purchase specification BEFORE opening an NDA or licensing call,
using strictly rights-cleared public evidence from https://aidata.broker/api/acquire/qualify.

Zero third-party dependencies (Python 3.9+ stdlib only). Never sends private data to the desk.

Examples:
  python3 tools/qualify-purchase.py --vertical cad-engineering --region us --budget 100k-500k --systems cad-plm,slack
  python3 tools/qualify-purchase.py --brief "US manufacturing CAD files and Slack threads, non-exclusive, $100k-$500k"
  python3 tools/qualify-purchase.py --vertical production-code --systems github --markdown > qualification-memo.md
  python3 tools/qualify-purchase.py --vertical enterprise-b2b --clinical  # exits 2 (out-of-scope)
"""

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_BASE = "https://aidata.broker"


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Qualify commercial AI training data supply fit against AIData.Broker public evidence before an NDA.",
    )
    p.add_argument("--base", default=DEFAULT_BASE, help=f"API base URL (default: {DEFAULT_BASE})")
    p.add_argument("--brief", help="Optional plain-English purchase brief (parsed into structured criteria server-side)")
    p.add_argument("--vertical", default="enterprise-b2b", help="Commercial supply track id (e.g. enterprise-b2b, production-code, cad-engineering, legal-finance, european-sovereign, rl-evals)")
    p.add_argument("--systems", default="", help="Comma-separated source system ids (e.g. slack,github,cad-plm,zendesk)")
    p.add_argument("--region", default="any", help="Region/ownership: any, us, eu, uk-ca, other, covered-foreign-person")
    p.add_argument("--language", default="any", help="Primary language: any, english, mostly-english, other")
    p.add_argument("--size", default="any", help="Seller size: any, 1-9, 10-49, 50-199, 200+")
    p.add_argument("--status", default="any", help="Seller status: any, operating, closing")
    p.add_argument("--exclusivity", default="non-exclusive", help="non-exclusive, exclusive, or either")
    p.add_argument("--budget", default="unsure", help="unsure, under-25k, 25k-100k, 100k-500k, 500k-plus")
    p.add_argument("--clinical", action="store_true", help="Include clinical / patient medical records (commercial hold)")
    p.add_argument("--bulk-sensitive", action="store_true", help="May include bulk US sensitive personal data under 28 CFR Part 202")
    p.add_argument("--no-ab2013-eu", action="store_true", help="Skip California AB 2013 and EU AI Act datasheet mapping")
    p.add_argument("--markdown", action="store_true", help="Print the ready-to-file Markdown procurement and legal memo")
    p.add_argument("--json", dest="as_json", action="store_true", help="Print the full raw JSON response")
    return p


def fetch_qualification(args: argparse.Namespace) -> dict:
    base = args.base.rstrip("/")
    endpoint = f"{base}/api/acquire/qualify"
    headers = {"User-Agent": "aidatabroker-qualify-cli/2026.12.30", "Accept": "application/json"}

    if args.brief:
        payload = json.dumps({"query": args.brief}).encode("utf-8")
        req = urllib.request.Request(
            endpoint,
            data=payload,
            method="POST",
            headers={**headers, "Content-Type": "application/json"},
        )
    else:
        params = {
            "vertical": args.vertical,
            "region": args.region,
            "language": args.language,
            "size": args.size,
            "status": args.status,
            "exclusivity": args.exclusivity,
            "budget": args.budget,
            "clinical": "1" if args.clinical else "0",
            "bulk_sensitive": "1" if args.bulk_sensitive else "0",
            "ab2013_eu": "0" if args.no_ab2013_eu else "1",
        }
        if args.systems.strip():
            params["systems"] = args.systems.strip()
        url = f"{endpoint}?{urllib.parse.urlencode(params)}"
        req = urllib.request.Request(url, method="GET", headers=headers)

    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def print_summary(data: dict) -> None:
    print(f"Verdict: {data.get('verdictLabel')} ({data.get('verdict')})")
    print(f"Track:   {data.get('track', {}).get('label')}")
    print(f"Summary: {data.get('verdictHeadline')}")
    if data.get("parsedSummary"):
        print(f"Parsed:  {data['parsedSummary']}")
    print()
    print("Key findings:")
    for r in data.get("reasons", []):
        print(f"  - {r}")
    print()
    se = data.get("supplyEvidence", {})
    ba = data.get("budgetAssessment", {})
    print(f"Supply:  {se.get('headlineCount')} {se.get('headlineLabel')} (min-group floor: {se.get('minGroupFloor')})")
    bench = " ".join(x for x in [ba.get("publicBenchmark"), ba.get("publicUnit")] if x)
    print(f"Pricing: {bench} | Budget status: {ba.get('status')}")
    if data.get("sourceSystemTerms"):
        print()
        print("Source-system export and AI-training terms:")
        for s in data["sourceSystemTerms"]:
            print(f"  - {s['name']}: export={s['exportLabel']} | API AI clause={s['apiLimitLabel']} | risk={s['riskLabel']}")
    ns = data.get("nextStep", {})
    print()
    print(f"Next step: {ns.get('summary')}")
    if ns.get("requestUrl"):
        print(f"Pre-filled buyer brief: {ns['requestUrl']}")


def main() -> int:
    args = build_parser().parse_args()
    try:
        data = fetch_qualification(args)
    except urllib.error.HTTPError as e:
        sys.stderr.write(f"HTTP {e.code}: {e.read().decode('utf-8', errors='replace')}\n")
        return 1
    except Exception as e:
        sys.stderr.write(f"Request failed: {e}\n")
        return 1

    if args.as_json:
        print(json.dumps(data, indent=2))
    elif args.markdown:
        print(data.get("dossierMarkdown", ""))
    else:
        print_summary(data)

    return 2 if data.get("verdict") == "out-of-scope" else 0


if __name__ == "__main__":
    sys.exit(main())
