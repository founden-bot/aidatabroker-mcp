"""Command-line interface for AIData.Broker MCP market intelligence."""

from __future__ import annotations

import argparse
import json
import sys

from .client import AIDataBrokerClient


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="aidata-broker",
        description="Query AIData.Broker AI training data prices, buyer terms, deals, and valuations.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("tools", help="List available MCP tools")

    p_rates = sub.add_parser("rates", help="Get market rates by data kind")
    p_rates.add_argument("--kind", default=None, help="e.g. video, audio-speech, source-code, company-records")

    p_buyers = sub.add_parser("buyers", help="Find active AI data buyers")
    p_buyers.add_argument("--kind", default=None)
    p_buyers.add_argument("--query", default=None)

    p_deals = sub.add_parser("deals", help="Search disclosed AI licensing deals")
    p_deals.add_argument("--query", default=None)
    p_deals.add_argument("--limit", type=int, default=10)

    p_terms = sub.add_parser("terms", help="Check SaaS export & AI training terms")
    p_terms.add_argument("system", help="e.g. Slack, Zendesk, Salesforce, GitHub")

    p_call = sub.add_parser("call", help="Call any MCP tool by name with JSON arguments")
    p_call.add_argument("tool")
    p_call.add_argument("--args", default="{}", help="JSON object of arguments")

    args = parser.parse_args(argv)
    client = AIDataBrokerClient()

    if args.cmd == "tools":
        out = [{"name": t.get("name"), "title": t.get("title")} for t in client.list_tools()]
    elif args.cmd == "rates":
        out = client.get_market_rates(kind=args.kind)
    elif args.cmd == "buyers":
        out = client.find_buyers(kind=args.kind, query=args.query)
    elif args.cmd == "deals":
        out = client.search_deals(query=args.query, limit=args.limit)
    elif args.cmd == "terms":
        out = client.check_software_terms(args.system)
    elif args.cmd == "call":
        out = client.call_tool(args.tool, json.loads(args.args))
    else:
        return 1

    print(json.dumps(out, indent=2) if not isinstance(out, str) else out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
