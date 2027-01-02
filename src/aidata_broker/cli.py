"""Command-line interface for AIData.Broker MCP market intelligence."""

from __future__ import annotations

import argparse
import json

from .client import AIDataBrokerClient


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="aidata-broker",
        description="Query AIData.Broker AI training data prices, anonymized Q1 supply, dataset licences, buyer terms, and valuations.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("tools", help="List available MCP tools")

    p_pipe = sub.add_parser("pipeline", help="Browse anonymized commercial supply cohorts for AI labs")
    p_pipe.add_argument("--kind", default=None)
    p_pipe.add_argument("--vertical", default=None)
    p_pipe.add_argument("--region", default=None, choices=["us", "eu", "uk-ca", "other"])
    p_pipe.add_argument("--industry", default=None)
    p_pipe.add_argument("--system", default=None)
    p_pipe.add_argument("--status", default=None, choices=["operating", "closing"])

    p_bl = sub.add_parser("buyer-list", help="Get direct non-partner buyer list coverage by modality")
    p_bl.add_argument("--kind", default=None)

    p_lc = sub.add_parser("licence-check", help="Check commercial use licence for a Hugging Face dataset")
    p_lc.add_argument("dataset", help="Hugging Face dataset ID or URL (e.g. openai/gsm8k)")

    p_ds = sub.add_parser("datasets", help="Search licensable evaluation, training, robotics, agent, and speech datasets")
    p_ds.add_argument("--area", default=None)
    p_ds.add_argument("--purpose", default=None)
    p_ds.add_argument("--use", default=None)
    p_ds.add_argument("--query", default=None)
    p_ds.add_argument("--limit", type=int, default=10)

    p_ab = sub.add_parser("ab2013", help="Fill an AB 2013 & EU AI Act training-data sheet for dataset names")
    p_ab.add_argument("datasets", nargs="+", help="One or more dataset names or Hugging Face IDs")

    p_rates = sub.add_parser("rates", help="Get market rates by data kind")
    p_rates.add_argument("--kind", default=None, help="company, code, video, audio, images, text, environment, physical, people or products")

    p_buyers = sub.add_parser("buyers", help="Find active AI data buyers")
    p_buyers.add_argument("--kind", default=None)
    p_buyers.add_argument("--query", default=None)

    p_deals = sub.add_parser("deals", help="Search disclosed AI licensing deals")
    p_deals.add_argument("--query", default=None)
    p_deals.add_argument("--limit", type=int, default=10)

    p_terms = sub.add_parser("terms", help="Check SaaS export & AI training terms")
    p_terms.add_argument("system", help="e.g. Slack, Zendesk, Salesforce, GitHub")

    p_vf = sub.add_parser("verify-fit", help="Keyless pre-licensing schema, coverage & eligibility check across all 20 market tables")
    p_vf.add_argument("--table", default=None)
    p_vf.add_argument("--use-case", default=None)
    p_vf.add_argument("--org-type", default=None)

    p_a2a = sub.add_parser("a2a", help="Query AIData.Broker via A2A JSON-RPC 2.0 (/api/a2a)")
    p_a2a.add_argument("prompt", help="Plain-English market, pricing, buyer, or dataset-rights query")

    p_call = sub.add_parser("call", help="Call any MCP tool by name with JSON arguments")
    p_call.add_argument("tool")
    p_call.add_argument("--args", default="{}", help="JSON object of arguments")

    args = parser.parse_args(argv)
    client = AIDataBrokerClient()

    if args.cmd == "tools":
        out = [{"name": t.get("name"), "title": t.get("title")} for t in client.list_tools()]
    elif args.cmd == "pipeline":
        out = client.browse_pipeline_supply(
            kind=args.kind,
            vertical=args.vertical,
            region=args.region,
            industry=args.industry,
            system=args.system,
            status=args.status,
        )
    elif args.cmd == "buyer-list":
        out = client.get_buyer_list_coverage(kind=args.kind)
    elif args.cmd == "licence-check":
        out = client.check_dataset_licence(args.dataset)
    elif args.cmd == "datasets":
        out = client.search_licensable_datasets(
            area=args.area, purpose=args.purpose, use=args.use, query=args.query, limit=args.limit
        )
    elif args.cmd == "ab2013":
        out = client.check_training_datasets(args.datasets)
    elif args.cmd == "rates":
        out = client.get_market_rates(kind=args.kind)
    elif args.cmd == "buyers":
        out = client.find_buyers(kind=args.kind, query=args.query)
    elif args.cmd == "deals":
        out = client.search_deals(query=args.query, limit=args.limit)
    elif args.cmd == "terms":
        out = client.check_software_terms(args.system)
    elif args.cmd == "verify-fit":
        out = client.verify_dataset_fit(table=args.table, use_case=args.use_case, org_type=args.org_type)
    elif args.cmd == "a2a":
        out = client.a2a_send(args.prompt)
    elif args.cmd == "call":
        out = client.call_tool(args.tool, json.loads(args.args))
    else:
        return 1

    print(json.dumps(out, indent=2) if not isinstance(out, str) else out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
