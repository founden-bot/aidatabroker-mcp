#!/usr/bin/env python3
"""Zero-dependency example: inspect AIData.Broker's anonymized commercial supply catalog
via both GET /acquire/catalog.json and the Streamable HTTP MCP tool browse_pipeline_supply.

Requires Python 3.9+ and no API key.
"""

import json
import urllib.request

CATALOG_URL = "https://aidata.broker/acquire/catalog.json"
MCP_URL = "https://aidata.broker/mcp"


def fetch_catalog() -> dict:
    req = urllib.request.Request(CATALOG_URL, headers={"Accept": "application/json", "User-Agent": "aidatabroker-example/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def call_browse_pipeline_supply(arguments: dict) -> dict:
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": "browse_pipeline_supply", "arguments": arguments},
    }
    req = urllib.request.Request(
        MCP_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "aidatabroker-example/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = resp.read().decode("utf-8")
    # Handle either plain JSON or SSE "data: {...}" lines
    for line in raw.splitlines():
        if line.startswith("data: "):
            raw = line[6:]
            break
    rpc = json.loads(raw)
    text = rpc["result"]["content"][0]["text"]
    return json.loads(text)


if __name__ == "__main__":
    catalog = fetch_catalog()
    totals = catalog["pipeline_totals"]
    print(
        f"Active commercial pipeline: {totals['introduction_consented_holders']} consented holders "
        f"({totals['rights_declared_owned_holders']} rights owned, {totals['us_uk_ca_eu_holders']} US/UK/CA/EU)"
    )
    print("Regions:", [(r["region"], r["holders"]) for r in catalog["by_region"]])
    print("Verticals:", [(v["id"], v["coverage"]["holders_count"], v["coverage"]["mode"]) for v in catalog["vertical_tracks"]])

    eu = call_browse_pipeline_supply({"vertical": "european-sovereign"})
    print("MCP EU Sovereign request URL:", eu.get("how_to_source", {}).get("request_url"))
