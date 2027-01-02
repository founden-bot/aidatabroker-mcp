"""CrewAI cookbook: source commercial AI training data and audit licences via AIData.Broker remote MCP.

Connects CrewAI's native MCPServerHTTP transport directly to https://aidata.broker/mcp (keyless public selection)
or unlocks all 20 tables with an optional AIDATABROKER_API_KEY from https://aidata.broker/datasets.

Requirements:
    pip install "crewai[tools]"
    export OPENAI_API_KEY="..."           # or ANTHROPIC_API_KEY / GEMINI_API_KEY per CrewAI LLM config
    # Optional: export AIDATABROKER_API_KEY="adb_..." (Market Data Licence: $490/mo or $4,900/yr)

Run:
    python examples/crewai-dataset-sourcing.py
"""

import os
from crewai import Agent, Crew, Task
from crewai.mcp import MCPServerHTTP


def build_mcp_server() -> MCPServerHTTP:
    headers = {}
    api_key = os.environ.get("AIDATABROKER_API_KEY")
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    return MCPServerHTTP(
        url="https://aidata.broker/mcp",
        headers=headers or None,
    )


def main() -> None:
    mcp_server = build_mcp_server()

    data_buyer_agent = Agent(
        role="AI Training Data Procurement & Compliance Analyst",
        goal=(
            "Audit commercial AI-training licences for candidate datasets, benchmark market pricing, "
            "and surface upfront-verified commercial supply tracks with primary sources."
        ),
        backstory=(
            "You evaluate third-party training corpora for frontier model and vertical AI teams. "
            "You verify commercial rights under California AB 2013 and EU AI Act Article 53(1)(d) "
            "using live AIData.Broker MCP tools before procurement."
        ),
        mcps=[mcp_server],
        verbose=True,
    )

    sourcing_task = Task(
        description=(
            "1. Call check_dataset_licence on 'openai/gsm8k' and 'lerobot/pusht' to report commercial-use status "
            "and any tag-vs-card licence traps.
"
            "2. Call browse_pipeline_supply for 'agent-trajectories' and 'robotics-embodied' to inspect anonymized "
            "commercial supply availability.
"
            "3. Call get_rates for 'company-records' and 'video' to report published median pricing.
"
            "4. Summarize next procurement links: https://aidata.broker/datasets (self-serve Market Data Licence) "
            "and https://aidata.broker/acquire (free verified supply sourcing)."
        ),
        expected_output=(
            "A structured Markdown procurement brief with licence verdicts, anonymized supply counts, "
            "sourced price medians, and direct AIData.Broker procurement links."
        ),
        agent=data_buyer_agent,
    )

    crew = Crew(agents=[data_buyer_agent], tasks=[sourcing_task], verbose=True)
    result = crew.kickoff()
    print(result)


if __name__ == "__main__":
    main()
