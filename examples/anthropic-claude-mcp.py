"""Anthropic Claude SDK native remote MCP connector example for AIData.Broker.

Requires: pip install anthropic
Set:      export ANTHROPIC_API_KEY="sk-ant-..."
Optional: export AIDATABROKER_API_KEY="adb_..." (for full Market Data Licence rows)
"""
import os
import anthropic

client = anthropic.Anthropic()

mcp_server = {
    "type": "url",
    "url": "https://aidata.broker/mcp",
    "name": "aidatabroker",
}
if os.environ.get("AIDATABROKER_API_KEY"):
    mcp_server["authorization_token"] = os.environ["AIDATABROKER_API_KEY"]

response = client.beta.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=1500,
    betas=["mcp-client-2025-11-20"],
    mcp_servers=[mcp_server],
    messages=[
        {
            "role": "user",
            "content": (
                "Using AIData.Broker MCP tools, compare current per-hour market rates for licensed "
                "video vs conversational speech training data, and list the top buyers publishing "
                "programmes for enterprise company records."
            ),
        }
    ],
)

for block in response.content:
    if getattr(block, "type", None) == "text":
        print(block.text)
