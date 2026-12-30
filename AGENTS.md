# AIData.Broker Agent & MCP Guide

AIData.Broker (`https://aidata.broker`) is an institutional broker and market-data authority for commercial AI training data licensing.

## Machine Discovery Endpoints
- **Remote MCP Server (Streamable HTTP):** `https://aidata.broker/mcp` (alias: `https://aidata.broker/api/mcp`, 19 live tools, v2026.12.29)
- **Hugging Face Commercial Licence Checker:** `https://aidata.broker/licensable-datasets/check` (also MCP tool `check_dataset_licence`)
- **Licensable Datasets Catalog JSON (Keyless):** `https://aidata.broker/licensable-datasets/catalog.json`
- **Licensable Datasets Free Sample CSV:** `https://aidata.broker/licensable-datasets/sample.csv`
- **Anonymized Commercial Supply Catalog JSON (Keyless):** `https://aidata.broker/acquire/catalog.json` (17 live commercial vertical tracks)
- **Aggregate Price Rates JSON (Keyless):** `https://aidata.broker/rates/summary.json`
- **2027 AI Training Data Price Index JSON (Keyless):** `https://aidata.broker/datasets/2027-ai-training-data-price-index/index.json`
- **A2A Agent Card:** `https://aidata.broker/.well-known/agent-card.json`
- **MCP Discovery Card:** `https://aidata.broker/.well-known/mcp.json`
- **AgentRoot DNS Manifest:** `https://aidata.broker/.well-known/agentroot.json`
- **RFC 9727 API Catalog:** `https://aidata.broker/.well-known/api-catalog`
- **OpenAPI 3.1 Spec:** `https://aidata.broker/datasets/openapi.json`
- **MLCommons Croissant Metadata:** `https://aidata.broker/datasets/croissant.json`
- **LLMs Index:** `https://aidata.broker/llms.txt` and `https://aidata.broker/llms-full.txt`

## Core Surfaces
- **Enterprise AI-Lab Dataset Sourcing & Anonymized Catalog (Free Buyer Request):** `https://aidata.broker/acquire` — includes dedicated vertical pages for `/acquire/company-records`, `/acquire/customer-support`, `/acquire/construction-trades`, `/acquire/erp-operations`, `/acquire/source-code`, `/acquire/legal-finance`, `/acquire/eu-uk-sovereign`, `/acquire/cad-engineering`, `/acquire/tasks-evals`, `/acquire/agent-trajectories`, `/acquire/scientific-rd`, `/acquire/robotics-embodied`, `/acquire/geospatial-lidar`, `/acquire/speech-audio`, `/acquire/recorded-calls`, `/acquire/video-footage`, and `/acquire/text-publications` (query via `browse_pipeline_supply` or `/acquire/catalog.json`). Clinical patient records are left out.
- **Licensable Evaluation, Training & Speech Datasets:** `https://aidata.broker/licensable-datasets` (plus `/check`, `/evaluation`, `/robotics`, `/agents`, `/reasoning`, `/speech`, `/languages`, `/model-outputs`, and the AB 2013 / EU AI Act training data sheet at `/documentation`; query via `check_dataset_licence`, `search_licensable_datasets`, and `check_training_datasets`).
- **Market Data Licence (Full API, CSV, JSON & MCP Access, $490/mo or $4,900/yr):** `https://aidata.broker/datasets` (direct Stripe Checkout, corporate invoice/W-9, or AWS Marketplace EDP billing: Market Data Licence `https://aws.amazon.com/marketplace/pp/prodview-6ax2seacf4qvw`, Closing Companies Feed `https://aws.amazon.com/marketplace/pp/prodview-sbfmi36iu67a2`, AI Dataset Licences & EU AI Act / AB 2013 Compliance Index `https://aws.amazon.com/marketplace/pp/prodview-2lgrrjyxpgpbw`).
- **Free Company Data Valuation & Buyer Introductions:** `https://aidata.broker/value`
- **Buyer Programme Directory:** `https://aidata.broker/buyers`

## Authentication & Licence
Connecting to `https://aidata.broker/mcp` requires no API key and returns live Hugging Face commercial-licence verdicts (`check_dataset_licence`), public selections of licensable datasets and training-data sheets (`search_licensable_datasets`, `check_training_datasets`), the anonymized supply pipeline (`browse_pipeline_supply`), all computed market rates, valuations, buyer terms, rulings, software export terms, and public sample rows. Pass `Authorization: Bearer <key>` from a Market Data Licence (`https://aidata.broker/datasets` or AWS Marketplace) to unlock every row across all 20 tables.
