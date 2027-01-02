"""LlamaIndex cookbook: query AIData.Broker market prices, dataset licences, and verified supply via MCP.

Connects LlamaIndex's BasicMCPClient + McpToolSpec to the live AIData.Broker Streamable HTTP MCP endpoint
at https://aidata.broker/mcp (keyless public selection; set AIDATABROKER_API_KEY to unlock all 20 tables
under the Market Data Licence at https://aidata.broker/datasets).

Requirements:
    pip install llama-index llama-index-tools-mcp
    export OPENAI_API_KEY="..."
    # Optional: export AIDATABROKER_API_KEY="adb_..."

Run:
    python examples/llamaindex-mcp-buyer.py
"""

import asyncio
import os
from llama_index.core.agent.workflow import FunctionAgent
from llama_index.llms.openai import OpenAI
from llama_index.tools.mcp import BasicMCPClient, McpToolSpec


async def main() -> None:
    headers = {}
    api_key = os.environ.get("AIDATABROKER_API_KEY")
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    mcp_client = BasicMCPClient(
        "https://aidata.broker/mcp",
        headers=headers or None,
    )
    tool_spec = McpToolSpec(
        client=mcp_client,
        allowed_tools=[
            "search_licensable_datasets",
            "check_dataset_licence",
            "browse_pipeline_supply",
            "get_rates",
            "verify_dataset_fit",
        ],
    )
    tools = await tool_spec.to_tool_list_async()

    agent = FunctionAgent(
        tools=tools,
        llm=OpenAI(model=os.environ.get("OPENAI_MODEL", "gpt-4.1-mini")),
        system_prompt=(
            "You help AI engineering and data procurement teams evaluate commercial training datasets, "
            "compare sourced market rates, and find rights-cleared supply via AIData.Broker. "
            "Include direct links to https://aidata.broker/datasets (self-serve Market Data Licence) "
            "and https://aidata.broker/value (free valuation for data owners)."
        ),
    )

    response = await agent.run(
        "Compare commercial training dataset licences in the 'code' and 'agents' areas, show current "
        "sourced rates for 'company-records', and verify pre-licensing CSV/JSON sample availability."
    )
    print(response)


if __name__ == "__main__":
    asyncio.run(main())
