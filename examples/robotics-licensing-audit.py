#!/usr/bin/env python3
"""Robotics & multimodal AI dataset licensing and pricing benchmark example.

Uses only the Python standard library and keyless AIData.Broker endpoints to:
  1. Check commercial-use rights on any public Hugging Face robotics dataset (e.g. lerobot/pusht)
  2. List commercial-clear robot training datasets from /licensable-datasets/catalog.json
  3. Pull sourced physical-world market pricing benchmarks from /rates/summary.json
     (falling back to /datasets/2027-ai-training-data-price-index/index.json)
  4. Inspect anonymized commercial robotics/embodied supply from /acquire/catalog.json

For full 785-dataset coverage and AB 2013 / EU AI Act batch checks, set AIDATA_BROKER_API_KEY
from a Market Data Licence (https://aidata.broker/datasets#licence).
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://aidata.broker"


def get_json(path: str):
    req = urllib.request.Request(
        f"{BASE}{path}",
        headers={"Accept": "application/json", "User-Agent": "aidatabroker-robotics-example/1.0"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    hf_set = sys.argv[1] if len(sys.argv) > 1 else "lerobot/pusht"
    print(f"1) Checking Hugging Face dataset licence: {hf_set}")
    lic = get_json(f"/api/datasets/licence?set={urllib.parse.quote(hf_set)}")
    chk = lic.get("check", {})
    print(f"   Verdict: {chk.get('use')} | Licence: {chk.get('licence')} | {chk.get('headline')}")
    if chk.get("concerns"):
        print(f"   Concerns: {[c.get('title') for c in chk['concerns']]}")

    print("\n2) Public robot training datasets allowing commercial use:")
    cat = get_json("/licensable-datasets/catalog.json")
    robot_sets = [
        d for d in cat.get("datasets", [])
        if "robot" in (d.get("subject", "") + " " + d.get("name", "")).lower()
        and d.get("commercial_use_code") in ("yes", "conditions")
    ]
    for d in robot_sets[:8]:
        print(f"   - {d.get('name')} ({d.get('licence')}, use={d.get('commercial_use_code')}, made={d.get('made_by')})")

    print("\n3) Sourced physical-world pricing benchmarks:")
    try:
        rates = get_json("/rates/summary.json")
        for b in rates.get("benchmarks", []):
            if b.get("id") == "physical-world":
                print(f"   - Headline: {b.get('headlineRange')} ({b.get('observations')} sourced observations)")
                for s in b.get("ratesBySide", []):
                    print(f"     * {s.get('sideLabel')} ({s.get('unit')}): median=${s.get('medianUsd')} (n={s.get('observations')})")
    except urllib.error.HTTPError:
        idx = get_json("/datasets/2027-ai-training-data-price-index/index.json")
        for m in idx.get("modalities", []):
            if "physical" in str(m).lower() or "robot" in str(m).lower():
                print(f"   - {m.get('name') or m.get('kind')}: {m}")

    print("\n4) Anonymized robotics & embodied supply pipeline (/acquire/catalog.json):")
    acq = get_json("/acquire/catalog.json")
    for v in acq.get("vertical_tracks", []):
        if "robot" in (v.get("id", "") + " " + v.get("label", "")).lower():
            cov = v.get("coverage", {})
            print(f"   - {v.get('label')}: {cov.get('holders_count')} {cov.get('description')} | {v.get('public_price_benchmark')} {v.get('price_unit')}")
            print(f"     Request URL: {v.get('request_url')}")

    print(f"\nLocal archive checker: {BASE}/tools/robotics-archive-check")
    print(f"Full 785-dataset Market Data Licence: {BASE}/datasets#licence")


if __name__ == "__main__":
    main()
