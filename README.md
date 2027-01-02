# AIData.Broker MCP Server, Claude Code Plugin & Agent Discovery Hub

[![AIData.Broker MCP connector](https://glama.ai/mcp/connectors/broker.aidata/market/badges/score.svg)](https://glama.ai/mcp/connectors/broker.aidata/market)

Official remote [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) server, Claude Code plugin, Gemini CLI extension, and SDK cookbooks for **[AIData.Broker](https://aidata.broker)** (`broker.aidata/market`).

AIData.Broker is a broker for companies selling their data. It introduces owners to AI buyers and publishes market data on commercial licensing.
- **For Post-Training, Evaluation & AI-Compliance Teams:** Check commercial licensing rights, code-versus-data licence mismatches, model-output training restrictions (GPT, Claude, Gemini, Llama, DeepSeek, Qwen, Mistral), and published fees across 785 evaluation, training, speech, and multilingual datasets at **[aidata.broker/licensable-datasets](https://aidata.broker/licensable-datasets)**, inspect the keyless catalog at **`GET /licensable-datasets/catalog.json`** or download the free real-column sample at **`GET /licensable-datasets/sample.csv`**, check any public Hugging Face dataset live at **[aidata.broker/licensable-datasets/check](https://aidata.broker/licensable-datasets/check)** (keyless **`GET /api/datasets/licence?set=owner/name`** or MCP tool **`check_dataset_licence`**), and fill in California AB 2013 & EU AI Act training data documentation at **[aidata.broker/licensable-datasets/documentation](https://aidata.broker/licensable-datasets/documentation)** or via **`search_licensable_datasets`** and **`check_training_datasets`**.
- **For Vertical & Institutional AI Engineering Teams:** Inspect anonymized, introduction-consented non-clinical commercial supply by vertical, jurisdiction (US, EU, UK & Canada), language, industry, company size, and source system at **[aidata.broker/acquire](https://aidata.broker/acquire)** or via **`browse_pipeline_supply`** and **`GET /acquire/catalog.json`** (no buyer fee, written 9-field datasheet before transfer, anonymous until mutual NDA).
- **For Economic Consulting, IP Valuation & Copyright Damages Teams:** Audit 1,879 sourced AI training data price observations, realized licensing deals, copyright settlements, and buyer contract clauses with primary source URLs and Wayback Machine snapshots at **[aidata.broker/comparables](https://aidata.broker/comparables)** (instant self-serve Market Data Licence at **[aidata.broker/datasets](https://aidata.broker/datasets)**).
- **For Market Research & Benchmarking Teams:** License all 20 structured market tables (licensable datasets, sourced prices, disclosed deals, active buyer programmes, vendors, lawsuits and rulings) under the **[Market Data Licence](https://aidata.broker/datasets)** ($490/mo or $4,900/yr per organisation, instant 1-click Stripe Checkout with VAT/EIN support and immediate access to the interactive 785-dataset licensing-readiness matrix, full-catalog AB 2013 & EU AI Act compliance workbench, Q1 change watchlist, CSV/JSON files, and API/MCP key).
- **For Commercial Data Holders:** Value your company's records, repositories, media, or RL environments free with no upload at **[aidata.broker/value](https://aidata.broker/value)** and request one-click introductions to every matching AI data buyer at no cost to the holder.

## Find a dataset or value one you own

**For buyers.** Choose [bookings and scheduling](https://aidata.broker/acquire/bookings-scheduling?utm_source=github.com&utm_medium=referral&utm_campaign=dataset_guides), [ad campaigns](https://aidata.broker/acquire/marketing-ad-ops?utm_source=github.com&utm_medium=referral&utm_campaign=dataset_guides), [CRM and sales operations](https://aidata.broker/acquire/crm-sales-ops?utm_source=github.com&utm_medium=referral&utm_campaign=dataset_guides), [ecommerce orders](https://aidata.broker/acquire/ecommerce-storefronts?utm_source=github.com&utm_medium=referral&utm_campaign=dataset_guides) or [internal knowledge bases](https://aidata.broker/acquire/internal-knowledge-wikis?utm_source=github.com&utm_medium=referral&utm_campaign=dataset_guides). Each guide explains which records to request, what rights to check and how to send an editable brief. Counts describe groups of companies that asked for introductions. Each owner still has to confirm its data fits your request.

For example, to check a CRM dataset exported from HubSpot, use this read-only request. It returns a link to a draft for review and sends nothing to an owner.

```sh
curl -fsS 'https://aidata.broker/api/acquire/qualify?vertical=crm-sales-ops&systems=hubspot&language=english&format=parquet'
```

**For owners.** Start with [payments processing](https://aidata.broker/for/fintech-and-payments-companies?utm_source=github.com&utm_medium=referral&utm_campaign=dataset_guides), [quantitative trading software](https://aidata.broker/for/quant-and-trading-firms?utm_source=github.com&utm_medium=referral&utm_campaign=dataset_guides), [GPU kernels and ML systems](https://aidata.broker/for/gpu-kernel-and-ml-systems-teams?utm_source=github.com&utm_medium=referral&utm_campaign=dataset_guides) or [legacy enterprise software](https://aidata.broker/for/legacy-and-enterprise-software-teams?utm_source=github.com&utm_medium=referral&utm_campaign=dataset_guides). The guide shows what to leave out before you describe the data for a free valuation. Keep source files, credentials, customer details and transaction records off the form. You can request introductions to matching buyers from your valuation.

## Anonymized Commercial Dataset Data-Card Schemas (Q1 2027)

Before sharing samples or signing NDAs, commercial dataset owners can validate their exports locally (zero network upload) and package a clean zero-PII pre-NDA inventory using our standard JSON Schemas in [`schemas/`](./schemas/README.md):

- **Vertical SaaS & Support Archives:** [`schemas/vertical-saas-support-datacard.schema.json`](./schemas/vertical-saas-support-datacard.schema.json): Zendesk, Intercom, Freshdesk, Help Scout, Jira & CRM ticket archives (local checker: **[aidata.broker/tools/support-archive-check](https://aidata.broker/tools/support-archive-check)**, Ruby CLI: `gem install aidatabroker && aidatabroker support <folder>`).
- **Specialized B2B Telemetry:** [`schemas/b2b-telemetry-datacard.schema.json`](./schemas/b2b-telemetry-datacard.schema.json): Non-public B2B SaaS workflow transitions, industrial sensor streams & tabular operational datasets.
- **Domain-Specific Corpora:** [`schemas/domain-corpus-datacard.schema.json`](./schemas/domain-corpus-datacard.schema.json): Private source code, CAD/BIM/PCB project bundles, non-patient R&D, finance/ops records & speech.

Inspect primary-sourced market comps and value your archive free at **[aidata.broker/records](https://aidata.broker/records)** and **[aidata.broker/value](https://aidata.broker/value)**, or get a self-serve **$49 Buyer List** at **[aidata.broker/buyer-list](https://aidata.broker/buyer-list)** when your dataset sits outside standard referral programmes.

## Machine Discovery Endpoints

| Surface | Endpoint |
|---|---|
| Remote MCP Server (Streamable HTTP) | `https://aidata.broker/mcp` (alias: `https://aidata.broker/api/mcp`) |
| Buyer and owner discovery | `https://aidata.broker/.well-known/ai-catalog.json` |
| Official MCP Registry & Directories | `broker.aidata/market` (`v2027.1.2`, 23 live tools) · [mcp.tc](https://mcp.tc/i/aidata-broker) · [Glama](https://glama.ai/mcp/connectors/broker.aidata/market) |
| Upfront-Verified Commercial Supply Catalog | `https://aidata.broker/acquire/verified` |
| Pre-Licensing Provenance & Schema Qualifier (UI + API) | `https://aidata.broker/acquire/qualify` & `POST https://aidata.broker/api/acquire/qualify` |
| Commercial Supply MLCommons Croissant 1.0 (Typed Schemas) | `https://aidata.broker/acquire/croissant.json` |
| Commercial Supply Atom 1.0 / WebSub Feed | `https://aidata.broker/acquire/feed.xml` |
| Market Data Licence Verifier & Exact-Schema Samples | `https://aidata.broker/datasets/verify` & `GET /datasets/samples/<id>.csv` |
| Live Hugging Face Dataset Licence Check (Keyless) | `GET https://aidata.broker/api/datasets/licence?set=<owner/name>` |
| Plain-Text AI Dataset Valuation Estimate (Keyless) | `GET https://aidata.broker/value/estimate?kind=<kind>` |
| Licensable Datasets Catalog JSON (Keyless) | `https://aidata.broker/licensable-datasets/catalog.json` |
| Licensable Datasets Free Sample CSV | `https://aidata.broker/licensable-datasets/sample.csv` |
| AB 2013 & EU AI Act Compliance API (Bearer) | `POST https://aidata.broker/api/datasets/compliance-check` |
| Dataset Change & Licence-Drift Watchlist API (Bearer) | `GET https://aidata.broker/api/datasets/watchlist` |
| Anonymized Supply Catalog JSON (Keyless) | `https://aidata.broker/acquire/catalog.json` |
| Self-Serve Buyer List Coverage (`get_buyer_list_coverage`) | `https://aidata.broker/buyer-list#coverage` |
| Aggregate Price Rates JSON (Keyless) | `https://aidata.broker/rates/summary.json` |
| 2027 AI Training Data Price Index JSON | `https://aidata.broker/datasets/2027-ai-training-data-price-index/index.json` |
| A2A Agent Card & JSON-RPC 2.0 Endpoint (v0.3.0) | `https://aidata.broker/.well-known/agent-card.json` -> `POST https://aidata.broker/api/a2a` (L1+L2 verified on `ip402.xyz`) |
| Personal Agent Protocol Card | `https://aidata.broker/.well-known/poppy.json` |
| Buyer Introductions Desk (Standard 10% Success Terms) | `https://aidata.broker/acquire/introductions` |
| MCP Discovery Card | `https://aidata.broker/.well-known/mcp.json` |
| AgentRoot DNS Manifest | `https://aidata.broker/.well-known/agentroot.json` |
| RFC 9727 API Catalog | `https://aidata.broker/.well-known/api-catalog` |
| OpenAPI 3.1 Spec | `https://aidata.broker/datasets/openapi.json` |
| MLCommons Croissant Metadata | `https://aidata.broker/datasets/croissant.json` |
| AI Documentation Index | `https://aidata.broker/llms.txt` & `https://aidata.broker/llms-full.txt` |

**Authentication:** Optional. Connect with zero credentials to query licensable datasets and AB 2013/EU AI Act training data sheets (public selection free), the anonymized supply pipeline (`browse_pipeline_supply`), computed market rates, buyer terms, court rulings, software export rules, valuations, and public sample rows. Pass `Authorization: Bearer <key>` from a [Market Data Licence](https://aidata.broker/datasets) to query every row across all 20 tables.

---

### Vertical SaaS & Customer Support Archive Checker (Python & RubyGems CLI)

- **Browser / Python CLI (zero upload):** [aidata.broker/tools/support-archive-check](https://aidata.broker/tools/support-archive-check) · [`tools/support-archive.py`](tools/support-archive.py)
- **RubyGems CLI (Vertical SaaS / Rails teams):** `gem install aidatabroker` ([rubygems.org/gems/aidatabroker](https://rubygems.org/gems/aidatabroker))
  - `aidatabroker support <folder>`: Audits Zendesk, Intercom, Freshdesk, Help Scout, Jira Service Management, HubSpot and Salesforce exports locally for patient PHI, API tokens/PCI digits, legal-hold/DPA queues, raw customer PII, bot noise, outcome metadata, engineering escalations and runbooks.
  - `aidatabroker cad <folder>`: Audits CAD, BIM, PCB, STEP, IFC and BOM folders locally for ITAR/EAR export controls, customer-NDA markers and title-block emails.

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

### 1b. Universal Agent Skill (`skills.sh` / Claude Code / Cursor / Codex / Antigravity / Windsurf)
Install the `ai-data-market` skill directly into any Agent Skills-compatible coding agent:
```bash
npx skills add founden-bot/aidatabroker-mcp
```

### 2. Claude (Web & Desktop)
Go to **Settings -> Connectors -> Add custom connector**, name it `AIData.Broker`, paste `https://aidata.broker/mcp`, and save.

### 3. Gemini CLI Extension
```bash
gemini extensions install https://github.com/founden-bot/aidatabroker-mcp
```

### 4. OpenAI Codex CLI
```bash
codex mcp add aidatabroker --url https://aidata.broker/mcp
```

### 5. Cursor
[**Add to Cursor**](https://cursor.com/install-mcp?name=aidatabroker&config=eyJ1cmwiOiJodHRwczovL2FpZGF0YS5icm9rZXIvbWNwIn0%3D), or put this in `.cursor/mcp.json`:
```json
{
  "mcpServers": {
    "aidatabroker": {
      "url": "https://aidata.broker/mcp"
    }
  }
}
```

### 6. VS Code
[**Add to VS Code**](https://vscode.dev/redirect/mcp/install?name=aidatabroker&config=%7B%22type%22%3A%22http%22%2C%22url%22%3A%22https%3A%2F%2Faidata.broker%2Fmcp%22%7D), or run:
```bash
code --add-mcp '{"name":"aidatabroker","type":"http","url":"https://aidata.broker/mcp"}'
```

### 7. Perplexity
Open **Plugins** in the sidebar, then **Add custom -> Add MCP connector**. Choose **Remote**, give it a name, paste `https://aidata.broker/mcp` and add it.

### 8. ChatGPT
Go to **Settings -> Apps & Connectors -> Advanced settings (Developer mode)**, create a connector pointing to `https://aidata.broker/mcp` with no authentication, and enable it in chat.

### 8b. A2A JSON-RPC 2.0 Clients (Stateless, Zero Auth)
Query dataset commercial licences, AB 2013 compliance, vertical supply counts, and market pricing directly over A2A v0.3.0 JSON-RPC 2.0 (`https://aidata.broker/.well-known/agent-card.json`):
```bash
curl -sS -X POST https://aidata.broker/api/a2a \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":"1","method":"message/send","params":{"message":{"role":"user","parts":[{"kind":"text","text":"What commercial AI training datasets and pricing benchmarks are available?"}]}}}'
```

### 9. Programmatic SDK Cookbooks (`examples/`)
- **Robotics & Multimodal Dataset Licensing & Pricing Audit (Keyless Python):** [`examples/robotics-licensing-audit.py`](examples/robotics-licensing-audit.py)
- **Browse Anonymized Supply Pipeline (Catalog JSON + MCP):** [`examples/browse-pipeline-supply.py`](examples/browse-pipeline-supply.py)
- **Anthropic Claude Python SDK (native MCP):** [`examples/anthropic-claude-mcp.py`](examples/anthropic-claude-mcp.py)
- **OpenAI Responses API / Agents SDK:** [`examples/openai-agents-mcp.py`](examples/openai-agents-mcp.py)
- **Zero-Dependency Python MCP Client:** [`examples/python-rates-benchmark.py`](examples/python-rates-benchmark.py)
- **Interactive Jupyter / Google Colab Notebook:** [`examples/ai-training-data-market-benchmarks.ipynb`](examples/ai-training-data-market-benchmarks.ipynb) [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/founden-bot/aidatabroker-mcp/blob/main/examples/ai-training-data-market-benchmarks.ipynb)
- **CrewAI (native Streamable HTTP MCP):** [`examples/crewai-dataset-sourcing.py`](examples/crewai-dataset-sourcing.py)
- **PydanticAI (typed AB 2013 & EU AI Act audit via MCP):** [`examples/pydantic-ai-ab2013-audit.py`](examples/pydantic-ai-ab2013-audit.py)
- **LlamaIndex (`BasicMCPClient` + `McpToolSpec`):** [`examples/llamaindex-mcp-buyer.py`](examples/llamaindex-mcp-buyer.py)
- **Vercel AI SDK (TypeScript `@ai-sdk/mcp`):** [`examples/vercel-ai-sdk-mcp.ts`](examples/vercel-ai-sdk-mcp.ts)
- **LangChain (`langchain-mcp-adapters`):** [`examples/langchain-buyer-tools.py`](examples/langchain-buyer-tools.py)
- **Google Gemini ADK (MCP Toolset):** [`examples/gemini-adk-mcp.py`](examples/gemini-adk-mcp.py)
- **A2A JSON-RPC 2.0 Buyer Client:** [`examples/a2a-jsonrpc-buyer.py`](examples/a2a-jsonrpc-buyer.py)
- **Node.js ESM Client:** [`examples/query-mcp.mjs`](examples/query-mcp.mjs)

### 10. Python Client & CLI (`aidata-broker`)
From [PyPI](https://pypi.org/project/aidata-broker/), with no dependencies (Python 3.9+):
```bash
pip install aidata-broker
aidata-broker rates --kind video
aidata-broker buyers --kind source-code
aidata-broker terms Slack
```

---

## Live Tools (23 Read-Only Tools)

### Licensable Datasets, Model-Output Terms & AI Compliance
- `check_dataset_licence` - Check any public Hugging Face dataset by name or URL (e.g. `openai/gsm8k`, `lerobot/pusht`) for commercial AI-training rights, tag-vs-README contradictions, code-only licences, upstream AI model-output limits and commercial alternatives.
- `search_licensable_datasets` - Search 785 evaluation, training (robotics, agent trajectories, code, reasoning, maths, instruction), speech, and multilingual datasets across 405 languages by `area`, `purpose` (`test` or `train`), `made` (`people`, `model`, `robot`, `simulation`, `mixed`), `model` (e.g. `Claude`, `GPT-4`, `DeepSeek-R1`, `Llama`), `language`, `use`, `route`, and `query`, with source quotes, code-vs-data licence checks, model-output terms, and published fees (public selection free; every set with Market Data Licence).
- `check_training_datasets` - Fill in the public source, owner, size, licence, synthetic-origin, and model-output terms fields required for California AB 2013 (Civil Code 3111) and the EU AI Act (Article 53(1)(d)) public training-data summary for any list of dataset names or Hugging Face / GitHub URLs, with an aggregated `readiness_scorecard` (and full-catalog upstream model-maker alerts with a Market Data Licence key).

### Buyer Supply Discovery, Provenance & Matching
- `qualify_purchase_fit` - Verify upfront commercial supply availability, standardized delivery schema fields, synthetic record format, cleaning/de-identification benchmarks, source-system export rules, US 28 CFR 202 thresholds, and AB 2013 / EU AI Act provenance readiness before requesting a quote.
- `browse_pipeline_supply` - Browse strictly anonymized aggregate counts of introduction-consented non-clinical commercial data holders across all 27 commercial vertical tracks (`enterprise-b2b`, `production-code`, `legal-finance`, `european-sovereign`, `cad-engineering`, `rl-evals`, `customer-support`, `construction-trades`, `erp-operations`, `payments-billing`, `product-analytics`, `recruiting-ats`, `bookings-scheduling`, `marketing-ad-ops`, `crm-sales-ops`, `ecommerce-storefronts`, `internal-knowledge-wikis`, `agent-trajectories`, `scientific-rd`, `robotics-embodied`, `geospatial-lidar`, `conversational-speech`, `recorded-calls`, `video-footage`, `text-publications`, `non-english-multilingual`, `industrial-telemetry`), region (`us`, `eu`, `uk-ca`, `other`), language, industry, company size, status (`operating` or `closing`), and source systems (`Slack`, `GitHub`, `QuickBooks`, `CAD`, `ERP`, `Jira`, `Zendesk`, `HubSpot`, `Notion`, `Procore`), with datasheet fields and pre-filled `/acquire` links (19 dedicated cohort buyer pages including `/acquire/non-english-multilingual`, `/acquire/industrial-telemetry`, `/acquire/production-code`, `/acquire/rl-evals`, `/acquire/recorded-calls`, `/acquire/cad-engineering`, `/acquire/enterprise-b2b`, `/acquire/payments-billing`, `/acquire/product-analytics`, `/acquire/recruiting-ats`, `/acquire/bookings-scheduling`, `/acquire/marketing-ad-ops`, `/acquire/crm-sales-ops`, `/acquire/ecommerce-storefronts`, and `/acquire/internal-knowledge-wikis`). Never names any holder.
- `find_lots` - Commercial data lots publicly listed across brokers' catalogues, normalised into one vocabulary.
- `find_vendors` - AI training data, RL environment, and evaluation vendors (public selection free; full directory with Market Data Licence).
- `find_buyers` & `match_ai_data_buyers` - Active AI training data buyers, what they buy, published pay ranges, eligibility rules, and payment terms.

### Market Pricing, Deals, Rankings & Legal Precedent
- `get_market_rates` - Normalised median, middle half, and range per comparable unit across video, speech, code, text, images, robotics, and company records, split by market side.
- `search_prices` - Individual sourced price observations with primary citations (public sample free with `self_serve_unlock` schema verification and instant Stripe checkout links; every row with Market Data Licence).
- `search_deals` - Disclosed AI data licensing deals with licensor, licensee, modality, term, and value (public selection free; every row with Market Data Licence).
- `rank_companies` & `compare_companies` - AI data labs, RL environment builders, and human-data companies ranked by revenue, valuation, and funding on record.
- `search_cases` - Lawsuits, court rulings, and regulatory decisions on AI training data.
- `list_datasets` - Catalogue of all 20 market tables, row counts, review dates, and Market Data Licence terms.
- `verify_dataset_fit` - Pre-purchase Market Data Licence verifier checking table schemas, filtered slice counts, sparse-column caveats, Closing Companies Feed eligibility, and live public-selection compliance/watchlist dry-runs across all 20 tables.
- `get_buyer_list_coverage` - Inspect no-route Buyer List coverage and buyer match depth by data kind and jurisdiction.
- `check_post_delivery_entitlement` & `check_eval_independence` - Check post-delivery licensing entitlement clauses and evaluation-benchmark independence rules.

### Valuation & SaaS Export Rights
- `value_data` & `estimate_dataset_value` - Indicative dollar valuation against sourced market prices and aggregate market benchmarks, with a pre-filled `/value` link.
- `check_software_terms` - What Slack, Google Workspace, Zendesk, Salesforce, GitHub, Jira, Notion, and other business systems' terms allow for export and AI training.

---

## Machine & Agent Discovery Protocols

AIData.Broker exposes standardized machine-readable endpoints for MCP clients, A2A agents, DNS-first resolvers, and LLM crawlers:

- **MCP Streamable HTTP:** `https://aidata.broker/mcp` (Official MCP Registry `broker.aidata/market` v2027.1.2, 23 tools including `qualify_purchase_fit`, `verify_dataset_fit`, `browse_pipeline_supply`, and `check_dataset_licence`)
- **Upfront-Verified Commercial Supply Catalog & Feeds:** `https://aidata.broker/acquire/verified` | `https://aidata.broker/acquire/qualify` | `https://aidata.broker/acquire/croissant.json` | `https://aidata.broker/acquire/feed.xml`
- **Licensable Datasets Catalog JSON & Free CSV Sample:** `https://aidata.broker/licensable-datasets/catalog.json` | `https://aidata.broker/licensable-datasets/sample.csv`
- **Anonymized Supply Catalog JSON:** `https://aidata.broker/acquire/catalog.json`
- **A2A Agent Card & JSON-RPC 2.0 Endpoint (v0.3.0):** `https://aidata.broker/.well-known/agent-card.json` -> `POST https://aidata.broker/api/a2a` (`message/send`, `tasks/get`; L1+L2 verified on `registry.ip402.xyz` `agt_66202928-9d36-4283-b6cc-5ed798d54f40` | [A2A Directory](https://a2a.directory/agents/aidata-broker) | [A2A Registry](https://www.a2a-registry.org/agent/broker.aidata.aidatabroker))
- **MCP Community Directories:** [mcp.tc/i/aidata-broker](https://mcp.tc/i/aidata-broker) | [Glama](https://glama.ai/mcp/connectors/broker.aidata/market)
- **AgentRoot DNS Manifest:** `https://aidata.broker/.well-known/agentroot.json` (`_agentroot.aidata.broker` TXT)
- **AID DNS Discovery:** `_agent.aidata.broker` TXT (`v=aid1;u=https://aidata.broker/mcp;p=mcp`)
- **OpenAPI 3.1 & RFC 9727 Catalog:** `https://aidata.broker/datasets/openapi.json` | `https://aidata.broker/.well-known/api-catalog`
- **Read the Docs (DR 92+ MkDocs & `llms.txt`):** [aidatabroker.readthedocs.io/en/latest/](https://aidatabroker.readthedocs.io/en/latest/) | `https://aidatabroker.readthedocs.io/en/latest/llms.txt`
- **LLM Documentation Indexes:** `https://aidata.broker/llms.txt` | `https://aidata.broker/llms-full.txt`
- **Reproducible Jupyter / Google Colab Notebook:** [2027-benchmarks-ab2013.ipynb](https://github.com/founden-bot/aidatabroker-mcp/blob/main/examples/2027-benchmarks-ab2013.ipynb) ([Open in Colab](https://colab.research.google.com/github/founden-bot/aidatabroker-mcp/blob/main/examples/2027-benchmarks-ab2013.ipynb))
- **Kaggle 2027 Public Benchmark Dataset:** [2027 AI Training Data Licensing & Pricing Benchmarks](https://www.kaggle.com/datasets/aidatabroker/ai-training-data-licensing-and-pricing-benchmarks) (public CSVs: price index, company-records size bands, 134-dataset licence sample)
- **Hugging Face Licence & AB 2013 Checker Guide (DEV.to):** [Checking Hugging Face dataset licences for commercial AI training and California AB 2013 compliance](https://dev.to/aidata_broker/checking-hugging-face-dataset-licences-for-commercial-ai-training-and-california-ab-2013-compliance-18h0)
- **Free Interactive HF Licence Checker & Keyless JSON API:** [aidata.broker/licensable-datasets/check](https://aidata.broker/licensable-datasets/check) (`GET https://aidata.broker/api/datasets/licence?set=<owner/name>`)

---

## Enterprise Procurement (Stripe, Invoice/PO, or AWS Marketplace)

Unlock full row-level access across all 20 tables (7,300+ primary-sourced records), 785+ licensable AI datasets, interactive workbenches, Bearer CI/CD APIs (`POST /api/datasets/compliance-check`, `GET /api/datasets/watchlist`), and unlimited MCP queries with one organisation **Market Data Licence** ($490/month or $4,900/year):

- **Corporate card (1-click instant access) or Invoice/PO + W-9:** [aidata.broker/datasets#licence](https://aidata.broker/datasets#licence)
- **AWS Marketplace (AI Dataset Licences & EU AI Act / AB 2013 Compliance Index):** [Subscribe on your AWS bill](https://aws.amazon.com/marketplace/pp/prodview-2lgrrjyxpgpbw)
- **AWS Marketplace (Market Data Licence, all 20 tables):** [Subscribe on your AWS bill](https://aws.amazon.com/marketplace/pp/prodview-6ax2seacf4qvw)

---

## Data Licensing & Attribution

When citing figures returned by this server, attribute **AIData.Broker**, the canonical page link, and the primary source publication. The underlying market tables are proprietary commercial research sold under the [AIData.Broker Market Data Licence](https://aidata.broker/legal/terms#market-data); this repository's client code, manifests, and examples are MIT-licensed.

## CI/CD Compliance CLI & GitHub Action (AB 2013 & EU AI Act)

Audit any `datasets.txt` training/evaluation manifest for commercial licensing rights, code-vs-data mismatches, "do not train" benchmark flags, and upstream GPT / Claude / Gemini / Llama output restrictions with zero Python dependencies:

```bash
python3 tools/ab2013-audit.py --input examples/sample-manifest.txt --fail-on barred,no-training
```

Or drop the composite GitHub Action directly into `.github/workflows/training-data-audit.yml`:

```yaml
- uses: founden-bot/aidatabroker-mcp@v2027.1.2
  with:
    manifest: datasets.txt
    format: markdown
    out: training-data-audit.md
    fail-on: barred,no-training
    # Optional: unlocks all 785+ vetted datasets via POST /api/datasets/compliance-check
    api-key: ${{ secrets.AIDATA_BROKER_API_KEY }}
```

- **Keyless mode:** checks the 134-dataset public selection and 35 upstream model-maker terms at `https://aidata.broker/licensable-datasets/catalog.json`.
- **Full-catalog mode:** set `AIDATA_BROKER_API_KEY` (Market Data Licence, $490/month or $4,900/year at [aidata.broker/datasets#licence](https://aidata.broker/datasets#licence) or [AWS Marketplace](https://aws.amazon.com/marketplace/pp/prodview-2lgrrjyxpgpbw)).
- **Interactive browser compliance sheet:** [aidata.broker/licensable-datasets/documentation](https://aidata.broker/licensable-datasets/documentation)
- **Proprietary commercial dataset sourcing (free buyer request):** [aidata.broker/acquire](https://aidata.broker/acquire#request)

## Local Zero-Network Archive Checkers (`tools/` & `/check/*.py`)

Run standalone Python standard-library checkers offline on proprietary archives (zero network calls, zero disk writes) to verify buyer readiness and generate a pre-filled valuation link:

- **Robotics, Teleoperation & Egocentric Video (`LeRobot`, `RLDS`, `ROS 2 / MCAP`, `HDF5`):** [`tools/robotics-archive.py`](tools/robotics-archive.py) · [Interactive browser checker](https://aidata.broker/tools/robotics-archive-check) · [Commercial robot datasets](https://aidata.broker/licensable-datasets/robotics)
  ```bash
  python3 tools/robotics-archive.py /path/to/lerobot-or-mcap-folder --json
  ```
- **Multilingual Speech, Dubbing & Broadcast Archives:** `curl -s https://aidata.broker/check/speech-archive.py -o speech-archive.py` · [Interactive checker](https://aidata.broker/tools/speech-archive-check)
- **Private Codebases:** `curl -s https://aidata.broker/check/codebase.py -o codebase.py` · [Interactive checker](https://aidata.broker/tools/codebase-check)
- **RL Task Sets & Evaluations:** `curl -s https://aidata.broker/check/task-set.py -o task-set.py` · [Interactive checker](https://aidata.broker/tools/task-set-check)
---

## Q1 2027 Non-Robotics Local Audit Tools (Zero Dependencies, Offline)

Run locally on your own machine (Python 3.9+ stdlib only, zero network calls, zero files uploaded) to verify licensing clearance, model-output restrictions, and buyer readiness before sharing samples or requesting introductions:

| Modality | Local Script | Browser Tool | What It Checks |
|---|---|---|---|
| **AI Agent Trajectories & Tool-Use Logs** | [`tools/agent-sessions.py`](tools/agent-sessions.py) | [aidata.broker/tools/agent-session-check](https://aidata.broker/tools/agent-session-check) | Parses Claude Code, Codex, Harbor (ATIF), SWE-agent, LangSmith, Langfuse, OpenTelemetry GenAI spans, OpenHands, OSWorld & JSONL logs; flags restricted upstream model-output terms, missing tool outputs, secrets, and email addresses |
| **Multilingual, Dubbing & Broadcast Speech** | [`tools/speech-archive.py`](tools/speech-archive.py) | [aidata.broker/tools/speech-archive-check](https://aidata.broker/tools/speech-archive-check) | Inspects WAV/FLAC acoustic headers (sample rate, bit depth, channels, duration), paired time-aligned transcripts (SRT, VTT, TextGrid, JSON), speaker consent, and rights clearance |
| **RL Task Sets & Evaluation Benchmarks** | [`tools/task-set.py`](tools/task-set.py) | [aidata.broker/tools/task-set-check](https://aidata.broker/tools/task-set-check) | Audits deduplication, automated grader presence, answer leakage, and containerization readiness |
| **Hugging Face Commercial Licence & AB 2013** | [`tools/ab2013-audit.py`](tools/ab2013-audit.py) | [aidata.broker/licensable-datasets/check](https://aidata.broker/licensable-datasets/check) | Checks public HF dataset cards for licence tag-vs-text contradictions, code-only traps, and upstream model-output terms |
| **Robotics & Multimodal Archives** | [`tools/robotics-archive.py`](tools/robotics-archive.py) | [aidata.broker/tools/robotics-archive-check](https://aidata.broker/tools/robotics-archive-check) | Inspects LeRobot, RLDS, ROS 2 / MCAP, HDF5, and egocentric video manifests |
| **CAD, BIM, PCB & Engineering Archives** | [`tools/cad-archive.py`](tools/cad-archive.py) | [aidata.broker/tools/cad-archive-check](https://aidata.broker/tools/cad-archive-check) | Inspects SolidWorks, Inventor, Fusion, Revit, KiCad, STEP, IFC, CAM & BOM folders; flags ITAR/EAR export-control terms, customer-NDA prints, flat meshes vs parametric models, and title-block emails |
| **Scientific, Chemistry & R&D Lab Archives (Non-Patient)** | [`tools/rd-archive.py`](tools/rd-archive.py) | [aidata.broker/tools/rd-archive-check](https://aidata.broker/tools/rd-archive-check) | Inspects Benchling/ELN tables, `.sdf`/`.cif`/`.jdx`/`.mzml`/`.ipynb` files; quarantines clinical/patient PHI, flags sponsor/export restrictions, and verifies failed/null run outcome labels |

### Run the Q1 Non-Robotics MCP + Audit Example
```bash
# Query live HF commercial licence check, agent-trajectory datasets, speech rates & Q1 supply pipeline via MCP:
python3 examples/non-robotics-q1-audit.py openai/gsm8k

# Audit local agent session traces offline:
python3 tools/agent-sessions.py /path/to/agent-logs --list
```

Browse the live MCP tools and test them online with MCP Inspector via the [Glama MCP connector listing](https://glama.ai/mcp/connectors/broker.aidata/market) or connect directly via the Official MCP Registry (`broker.aidata/market`, `https://aidata.broker/mcp`).
## Agent Framework Examples (v2027.1.2)

Ready-to-run examples using `pip install aidata-broker==2027.1.2`:

- **LangChain / LangGraph tools:** [`examples/langchain-buyer-tools.py`](examples/langchain-buyer-tools.py) (keyless `/api/datasets/verify` coverage verification + `/api/a2a` market queries)
- **Google Gemini CLI & ADK (MCP + A2A):** [`examples/gemini-adk-mcp.py`](examples/gemini-adk-mcp.py) (reads `/.well-known/agent-card.json`, verifies table coverage, and queries `/api/a2a`)
- **Stateless A2A JSON-RPC 2.0 buyer workflow:** [`examples/a2a-jsonrpc-buyer.py`](examples/a2a-jsonrpc-buyer.py)
- **Claude & OpenAI Agents MCP examples:** [`examples/anthropic-claude-mcp.py`](examples/anthropic-claude-mcp.py) | [`examples/openai-agents-mcp.py`](examples/openai-agents-mcp.py)

## Public 2027 Benchmark Mirrors & Documentation Indexes

- **Context7 (Claude Code, Cursor, Gemini CLI):** [aidatabroker-mcp](https://context7.com/founden-bot/aidatabroker-mcp) | [aidatabroker-2027-valuation-benchmarks](https://context7.com/founden-bot/aidatabroker-2027-valuation-benchmarks)
- **Zenodo DOI (January 2027 aggregate benchmarks):** [`10.5281/zenodo.25889919`](https://doi.org/10.5281/zenodo.25889919)
- **OpenML Aggregate Benchmark:** [Dataset #48786](https://www.openml.org/d/48786)
- **Internet Archive:** [aidatabroker-2027-01-ai-training-data-pricing-valuation-benchmarks](https://archive.org/details/aidatabroker-2027-01-ai-training-data-pricing-valuation-benchmarks)
- **Self-Serve Market Data Licence ($490/month or $4,900/year):** [aidata.broker/datasets](https://aidata.broker/datasets) | [Pre-licensing verifier](https://aidata.broker/datasets/verify) | [Free Q1 dataset sourcing](https://aidata.broker/acquire)

## Robotics, Multimodal & RL Environments Resources (2027)

- **Read the Docs Guide:** [Robotics, Multimodal & RL Environments Benchmarks](https://aidatabroker.readthedocs.io/en/latest/robotics-and-rl-environments/)
- **Zenodo Archival DOI (CC BY 4.0):** [10.5281/zenodo.25896381](https://zenodo.org/records/25896381)
- **Live Keyless Commercial Licence Verifier:** [aidata.broker/datasets/verify](https://aidata.broker/datasets/verify) (`GET https://aidata.broker/api/datasets/verify?repo=lerobot/pusht`)
- **Curated Research Index (Are.na):** [2027 AI Training Data Licensing, Robotics & Multimodal Benchmarks](https://www.are.na/aidata-broker/2027-ai-training-data-licensing-robotics-multimodal-benchmarks)
- **Engineering Guide (DEV.to):** [2027 Robotics Teleop, Multimodal Video & RL Dataset Licensing](https://dev.to/aidata_broker/2027-robotics-teleop-multimodal-video-rl-dataset-licensing-verified-rates-and-automated-licence-45e1)
- **OpenML Robotics & Multimodal Benchmark Dataset:** [openml.org/d/48787](https://www.openml.org/d/48787)
- **CI/CD Commercial Licence Audit (GitHub Actions):** [`examples/github-action-ab2013-dataset-audit.yml`](./examples/github-action-ab2013-dataset-audit.yml)
- **n8n Workflow Template (submitted `#27440`):** [`examples/n8n-dataset-licence-verifier.json`](./examples/n8n-dataset-licence-verifier.json)
