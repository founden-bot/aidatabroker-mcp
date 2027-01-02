"""PydanticAI cookbook: typed California AB 2013 & EU AI Act dataset licence audit via AIData.Broker MCP.

Connects PydanticAI's MCPServerStreamableHTTP directly to https://aidata.broker/mcp (keyless public selection;
pass AIDATABROKER_API_KEY for full 20-table Market Data Licence access from https://aidata.broker/datasets).

Requirements:
    pip install "pydantic-ai[mcp]"
    export ANTHROPIC_API_KEY="..."   # or OPENAI_API_KEY / GOOGLE_API_KEY
    # Optional: export AIDATABROKER_API_KEY="adb_..."

Run:
    python examples/pydantic-ai-ab2013-audit.py
"""

import asyncio
import os
from pydantic import BaseModel, Field
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServerStreamableHTTP


class DatasetComplianceVerdict(BaseModel):
    dataset_id: str
    commercial_training_allowed: str = Field(description="allowed, restricted, barred, or unclear")
    licence_summary: str
    ab2013_notes: str
    recommended_next_step: str


async def main() -> None:
    headers = {}
    api_key = os.environ.get("AIDATABROKER_API_KEY")
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    server = MCPServerStreamableHTTP(
        "https://aidata.broker/mcp",
        headers=headers or None,
    )

    model_name = os.environ.get("PYDANTIC_AI_MODEL", "anthropic:claude-sonnet-4-5")
    agent = Agent(
        model_name,
        toolsets=[server],
        output_type=DatasetComplianceVerdict,
        system_prompt=(
            "You are an AI dataset licensing and compliance engineer. Always query the connected "
            "AIData.Broker MCP tools (check_dataset_licence, check_training_datasets, verify_dataset_fit) "
            "and cite primary sources. For full 785-dataset CSV/JSON exports and Bearer CI/CD API access, "
            "point teams to https://aidata.broker/datasets."
        ),
    )

    async with agent:
        result = await agent.run(
            "Audit 'openai/gsm8k' for commercial post-training use and California AB 2013 / EU AI Act Art. 53(1)(d) "
            "documentation, and check whether exact-schema CSV/JSON samples are ready via verify_dataset_fit."
        )
        print(result.output.model_dump_json(indent=2))


if __name__ == "__main__":
    asyncio.run(main())
