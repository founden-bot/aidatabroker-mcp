# AIData.Broker MCP Server, Claude Code Plugin & Agent Discovery Hub

Official remote [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) server, Claude Code plugin, Gemini CLI extension, and SDK cookbooks for **[AIData.Broker](https://aidata.broker)** (`broker.aidata/market`).

AIData.Broker is an institutional broker and market-data authority for commercial AI training data licensing:
- **For Enterprise AI Labs & ML Data Teams:** Source rights-cleared proprietary company datasets (records, codebases, audio, video, robotics) at **[aidata.broker/acquire](https://aidata.broker/acquire)** (no buyer fee, written datasheet before transfer, anonymous until NDA), or license all 18 structured market tables (1,791+ sourced prices, 143+ disclosed deals, 47 active buyer programmes, vendors, lawsuits and rulings) under the **[Market Data Licence](https://aidata.broker/datasets)** ($490/mo or $4,900/yr per organisation).
- **For Institutional Data Holders:** Value your company's records, repositories, media, or RL environments free with no upload at **[aidata.broker/value](https://aidata.broker/value)** and request one-press introductions to every matching AI data buyer at no cost to the holder.

## Machine Discovery Endpoints

| Surface | Endpoint |
|---|---|
| Remote MCP Server (Streamable HTTP) | `https://aidata.broker/mcp` (alias: `https://aidata.broker/api/mcp`) |
| Official MCP Registry | `broker.aidata/market` (`v2026.12.13`) |
| A2A Agent Card | `https://aidata.broker/.well-known/agent-card.json` |
| MCP Discovery Card | `https://aidata.broker/.well-known/mcp.json` |
| RFC 9727 API Catalog | `https://aidata.broker/.well-known/api-catalog` |
| OpenAPI 3.1 Spec | `https://aidata.broker/datasets/openapi.json` |
| MLCommons Croissant Metadata | `https://aidata.broker/datasets/croissant.json` |
| AI Documentation Index | `https://aidata.broker/llms.txt` & `https://aidata.broker/llms-full.txt` |

**Authentication:** Optional. Connect with zero credentials to query computed market rates, buyer terms, court rulings, software export rules, valuations, and public sample rows. Pass `Authorization: Bearer <key>` from a [Market Data Licence](https://aidata.broker/datasets) to query every row across all 18 tables.

---

## Quick Start by Client

### 1. Claude Code (Plugin Marketplace or CLI)
Install as a Claude Code plugin (includes the `ai-data-market` skill + MCP server):
```bash
/plugin marketplace add founden-bot/aidatabroker-mcp
/plugin install aidata-broker@aidata-broker
```
Or add the remote HTTP MCP server directly via CLI:
```bash
claude mcp add --transport http aidatabroker https://aidata.broker/mcp
```
With a Market Data Licence key:
```bash
claude mcp add --transport http aidatabroker https://aidata.broker/mcp --header "Authorization: Bearer adb_your_key"
```

### 2. Claude (Web & Desktop)
Go to **Settings -> Connectors -> Add custom connector**, name it `AIData.Broker`, paste `https://aidata.broker/mcp`, and save.

### 3. Gemini CLI Extension
```bash
gemini extensions install https://github.com/founden-bot/aidatabroker-mcp
```

### 4. Cursor, Windsurf, Cline & VS Code (`.mcp.json`)
```json
{
  "mcpServers": {
    "aidatabroker": {
      "url": "https://aidata.broker/mcp"
    }
  }
}
```

### 5. ChatGPT
Go to **Settings -> Apps & Connectors -> Advanced settings (Developer mode)**, create a connector pointing to `https://aidata.broker/mcp` with no authentication, and enable it in chat.

### 6. Programmatic SDK Cookbooks (`examples/`)
- **Anthropic Claude Python SDK (native MCP):** [`examples/anthropic-claude-mcp.py`](examples/anthropic-claude-mcp.py)
- **OpenAI Responses API / Agents SDK:** [`examples/openai-agents-mcp.py`](examples/openai-agents-mcp.py)
- **Zero-Dependency Python MCP Client:** [`examples/python-rates-benchmark.py`](examples/python-rates-benchmark.py)
- **Interactive Jupyter / Google Colab Notebook:** [`examples/ai-training-data-market-benchmarks.ipynb`](examples/ai-training-data-market-benchmarks.ipynb) [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/founden-bot/aidatabroker-mcp/blob/main/examples/ai-training-data-market-benchmarks.ipynb)
- **Node.js ESM Client:** [`examples/query-mcp.mjs`](examples/query-mcp.mjs)

### 7. Python Client & CLI (`aidata-broker`)
Install directly from GitHub (zero external dependencies, Python 3.9+):
```bash
pip install git+https://github.com/founden-bot/aidatabroker-mcp.git
aidata-broker rates --kind video
aidata-broker buyers --kind source-code
aidata-broker terms Slack
```
```python
from aidata_broker import AIDataBrokerClient

client = AIDataBrokerClient()  # or AIDataBrokerClient(api_key="adb_...")
print(client.get_market_rates(kind="video"))
print(client.find_buyers(kind="company-records"))
```

---

## Live Tools (30 Read-Only Tools)

### Market Pricing, Buyer Intelligence & Deal Benchmarks
- `get_market_rates` - Normalised median and range per unit across video, speech, code, text, images, robotics, and company records, split by market side.
- `search_prices` - Sourced public price observations with primary citations (public sample free; full 1,791+ rows with Market Data Licence).
- `find_buyers` - Active AI training data buyers, what they buy, published pay ranges, eligibility floors, and payment terms.
- `find_vendors` - AI training data, RL environment, and evaluation vendors (public selection free; full directory with Market Data Licence).
- `search_deals` - Disclosed AI data licensing deals with licensor, licensee, modality, term, and value.
- `rank_companies` & `compare_companies` - AI data labs and human-data companies ranked by revenue, valuation, and funding on record.
- `find_lots` - Commercial data lots currently listed across public catalogues.
- `search_cases` - Lawsuits, court rulings, and regulatory decisions on AI training data.
- `list_datasets` - Full catalogue of all 18 market tables, row counts, review dates, and Market Data Licence terms.

### Valuation, Rights Clearance & Deal Modeling
- `value_data` - Indicative dollar valuation against sourced market prices with direct `/value` link.
- `estimate_dataset_licensing_valuation` & `estimate_dataset_value` - 2027 commercial licensing range and per-unit rate modeling for data holders and AI-lab buyers.
- `estimate_licensing_royalty`, `compare_licensing_deal_structures`, `calculate_deal_structure_roi`, `model_dataset_licensing_deal` - Upfront lump-sum vs annual refresh vs per-token royalty modeling and exclusive vs non-exclusive comparisons.
- `check_software_terms` - What Slack, Google Workspace, Zendesk, Salesforce, GitHub, Jira, and 12+ other systems' terms allow for export and AI training.
- `audit_data_rights_readiness`, `score_dataset_rights_readiness`, `grade_licensing_readiness_checklist`, `grade_dataset_readiness`, `build_data_room_compliance_checklist` - Chain-of-title, PII redaction, and AI-lab data-room readiness checks.
- `match_ai_data_buyers`, `dataset_buyer_matcher`, `compare_licensing_channels` - Match modalities and volumes to active buyer demand and compare licensing channels.
- `get_commercial_licensing_benchmarks`, `get_licensing_compliance_guide`, `estimate_dataset_packaging`, `generate_licensing_rfp` - Commercial rate bands, legal playbooks, sample sizing, and RFP manifests.

---

## Machine & Agent Discovery Protocols

AIData.Broker exposes standardized machine-readable endpoints for MCP clients, A2A agents, DNS-first resolvers, and LLM crawlers:

- **MCP Streamable HTTP:** `https://aidata.broker/mcp` (Official MCP Registry `broker.aidata/market` v2026.12.13)
- **A2A Agent Card (v0.3 + v1.0):** `https://aidata.broker/.well-known/agent-card.json` ([A2A Directory](https://a2a.directory/agents/aidata-broker) | [A2A Registry](https://www.a2a-registry.org/agent/broker.aidata.aidatabroker))
- **AgentRoot DNS Manifest:** `https://aidata.broker/.well-known/agentroot.json` (`_agentroot.aidata.broker` TXT)
- **AID DNS Discovery:** `_agent.aidata.broker` TXT (`v=aid1;u=https://aidata.broker/mcp;p=mcp`)
- **OpenAPI 3.1 & RFC 9727 Catalog:** `https://aidata.broker/datasets/openapi.json` | `https://aidata.broker/.well-known/api-catalog` ([Postman Public Workspace](https://www.postman.com/aidatabroker-3874471/aidata-broker-ai-training-data-market-api-mcp))
- **LLM Documentation Indexes:** `https://aidata.broker/llms.txt` | `https://aidata.broker/llms-full.txt` ([Context7](https://context7.com/founden-bot/aidatabroker-mcp))

---

## Data Licensing & Attribution

When citing figures returned by this server, attribute **AIData.Broker**, the canonical page link, and the primary source publication. The underlying market tables are proprietary commercial research sold under the [AIData.Broker Market Data Licence](https://aidata.broker/legal/terms#market-data); this repository's client code, manifests, and examples are MIT-licensed.
