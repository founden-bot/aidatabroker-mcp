#!/usr/bin/env python3
"""
Zero-dependency CLI for AI-lab and enterprise data procurement teams to inspect
AIData.Broker's upfront-verified commercial private-dataset supply tracks.

Reads only public, strictly anonymized machine-readable endpoints:
  - https://aidata.broker/acquire/catalog.json
  - https://aidata.broker/acquire/croissant.json (MLCommons Croissant 1.0 JSON-LD)
  - https://aidata.broker/acquire/feed.xml       (Atom 1.0 supply feed)

Usage:
  python3 tools/buyer-supply-watch.py
  python3 tools/buyer-supply-watch.py --vertical cad-engineering
  python3 tools/buyer-supply-watch.py --query robotics --json
  python3 tools/buyer-supply-watch.py --croissant > aidatabroker-supply-croissant.json
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
import xml.etree.ElementTree as ET

CATALOG_URL = "https://aidata.broker/acquire/catalog.json"
CROISSANT_URL = "https://aidata.broker/acquire/croissant.json"
FEED_URL = "https://aidata.broker/acquire/feed.xml"
VERIFIED_URL = "https://aidata.broker/acquire/verified"


def fetch_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "aidatabroker-buyer-supply-watch/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect AIData.Broker upfront-verified commercial AI training supply.")
    parser.add_argument("--vertical", help="Filter by exact vertical track id (e.g. cad-engineering, enterprise-b2b, production-code)")
    parser.add_argument("--query", help="Case-insensitive keyword filter across track label, summary, and rights gate")
    parser.add_argument("--json", action="store_true", help="Emit matching tracks as JSON")
    parser.add_argument("--croissant", action="store_true", help="Print the raw MLCommons Croissant 1.0 JSON-LD commercial supply catalog")
    parser.add_argument("--feed", action="store_true", help="List entries from the Atom 1.0 commercial supply feed")
    args = parser.parse_args()

    if args.croissant:
        print(fetch_text(CROISSANT_URL))
        return 0

    if args.feed:
        root = ET.fromstring(fetch_text(FEED_URL))
        ns = {"a": "http://www.w3.org/2005/Atom"}
        for entry in root.findall("a:entry", ns):
            title = (entry.findtext("a:title", "", ns) or "").strip()
            updated = (entry.findtext("a:updated", "", ns) or "").strip()
            link_el = entry.find("a:link[@rel='alternate']", ns)
            href = link_el.attrib.get("href", "") if link_el is not None else ""
            print(f"{updated[:10]}  {title}\n  {href}")
        return 0

    catalog = json.loads(fetch_text(CATALOG_URL))
    tracks = catalog.get("vertical_tracks", [])
    if args.vertical:
        tracks = [t for t in tracks if t.get("id") == args.vertical]
    if args.query:
        q = args.query.lower()
        tracks = [
            t for t in tracks
            if q in (t.get("id", "") + " " + t.get("label", "") + " " + t.get("summary", "") + " " + t.get("rights_gate", "")).lower()
        ]

    if args.json:
        print(json.dumps({
            "source": catalog.get("source"),
            "verified_supply_page": VERIFIED_URL,
            "croissant_url": CROISSANT_URL,
            "atom_feed_url": FEED_URL,
            "reviewed_at": catalog.get("reviewed_at"),
            "tracks": tracks,
        }, indent=2))
        return 0

    totals = catalog.get("pipeline_totals", {})
    print(f"AIData.Broker Upfront-Verified Commercial Supply (reviewed {catalog.get('reviewed_at', 'n/a')})")
    print(f"Consented holders: {totals.get('introduction_consented_holders')} | Rights-owned: {totals.get('rights_declared_owned_holders')} | US/UK/CA/EU: {totals.get('us_uk_ca_eu_holders')}")
    print(f"Verified catalog: {VERIFIED_URL}")
    print(f"Croissant 1.0:    {CROISSANT_URL}")
    print(f"Atom 1.0 feed:    {FEED_URL}\n")
    for t in tracks:
        cov = t.get("coverage", {})
        bench = t.get("public_price_benchmark") or "Priced per lot"
        unit = f" {t['price_unit']}" if t.get("price_unit") else ""
        print(f"- [{t.get('id')}] {t.get('label')}")
        print(f"  Coverage:  {cov.get('description')}")
        print(f"  Benchmark: {bench}{unit}")
        print(f"  Rights:    {t.get('rights_gate')}")
        print(f"  Request:   {t.get('request_url')}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
