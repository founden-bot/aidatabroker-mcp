"""OpenAI Responses API remote MCP connector example for AIData.Broker.

Requires: pip install openai
Set:      export OPENAI_API_KEY="sk-..."
Optional: export AIDATABROKER_API_KEY="adb_..." (for full Market Data Licence rows)
"""
import os
from openai import OpenAI

client = OpenAI()

mcp_tool = {
    "type": "mcp",
    "server_label": "aidatabroker",
    "server_url": "https://aidata.broker/mcp",
    "require_approval": "never",
}
if os.environ.get("AIDATABROKER_API_KEY"):
    mcp_tool["headers"] = {"Authorization": f"Bearer {os.environ['AIDATABROKER_API_KEY']}"}

resp = client.responses.create(
    model="gpt-5.2",
    tools=[mcp_tool],
    input=(
        "Query AIData.Broker for current licensed AI training data rates across source code "
        "and company records, plus recent disclosed AI data licensing deals."
    ),
)
print(resp.output_text)
