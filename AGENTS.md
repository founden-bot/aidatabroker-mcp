# AIData.Broker Agent & MCP Guide

AIData.Broker (`https://aidata.broker`) is an institutional broker and market-data authority for commercial AI training data licensing.

## Machine Discovery Endpoints
- **Remote MCP Server (Streamable HTTP):** `https://aidata.broker/mcp` (alias: `https://aidata.broker/api/mcp`, Official MCP Registry `broker.aidata/market` v2027.1.2, 23 live read-only tools; also listed at `https://mcp.tc/i/aidata-broker` and `https://glama.ai/mcp/connectors/broker.aidata/market`)
- **Upfront-Verified Commercial Supply Catalog:** `https://aidata.broker/acquire/verified`
- **Pre-Licensing Provenance, Rights-Chain & Schema Qualifier (Keyless API + UI):** `https://aidata.broker/acquire/qualify` (`GET/POST https://aidata.broker/api/acquire/qualify`, MCP tool `qualify_purchase_fit`)
- **MLCommons Croissant 1.0 Commercial Supply DataCatalog (Keyless JSON-LD with typed recordSets):** `https://aidata.broker/acquire/croissant.json`
- **Atom 1.0 / WebSub Commercial Supply Feed:** `https://aidata.broker/acquire/feed.xml`
- **Anonymized Commercial Supply Catalog JSON (Keyless):** `https://aidata.broker/acquire/catalog.json` (27 live commercial vertical tracks across enterprise B2B, source code, robotics/teleoperation, multimodal video/speech/geospatial, CAD/BIM, and RL evals)
- **Market Data Licence Pre-Purchase Verifier & Exact-Schema Samples (All 20 Tables):** `https://aidata.broker/datasets/verify` (`GET/POST https://aidata.broker/api/datasets/verify`, `GET https://aidata.broker/datasets/samples/<id>.csv|json`, MCP tool `verify_dataset_fit`)
- **Commercial Dataset Licence Checker:** `https://aidata.broker/licensable-datasets/check` (`GET https://aidata.broker/api/datasets/licence?set=<owner/name>`, MCP tool `check_dataset_licence`)
- **Licensable Datasets Catalog JSON & Free Sample CSV (Keyless):** `https://aidata.broker/licensable-datasets/catalog.json` and `https://aidata.broker/licensable-datasets/sample.csv`
- **Aggregate Price Rates JSON (Keyless):** `https://aidata.broker/rates/summary.json`
- **2027 AI Training Data Price Index JSON (Keyless):** `https://aidata.broker/datasets/2027-ai-training-data-price-index/index.json`
- **A2A Agent Card & Stateless JSON-RPC 2.0 Endpoint (v0.3.0):** `https://aidata.broker/.well-known/agent-card.json` -> `POST https://aidata.broker/api/a2a` (`message/send`, `SendMessage`, `tasks/get`, `GetTask`; L1+L2 verified on `registry.ip402.xyz` `agt_66202928-9d36-4283-b6cc-5ed798d54f40` and indexed at `https://www.a2a-registry.org/agent/broker.aidata.aidatabroker`)
- **MCP Discovery Card:** `https://aidata.broker/.well-known/mcp.json`
- **AgentRoot DNS Manifest:** `https://aidata.broker/.well-known/agentroot.json`
- **RFC 9727 API Catalog:** `https://aidata.broker/.well-known/api-catalog`
- **OpenAPI 3.1 Spec:** `https://aidata.broker/datasets/openapi.json`
- **MLCommons Croissant Metadata (Market Tables):** `https://aidata.broker/datasets/croissant.json`
- **LLMs Index:** `https://aidata.broker/llms.txt` and `https://aidata.broker/llms-full.txt`

## Core Surfaces
- **Enterprise AI-Lab, Robotics & Multimodal Dataset Sourcing (Free Buyer Request):** `https://aidata.broker/acquire`, `https://aidata.broker/acquire/verified`, and `https://aidata.broker/acquire/qualify`. Covers 27 commercial vertical tracks including `enterprise-b2b`, `production-code`, `legal-finance`, `european-sovereign`, `cad-engineering`, `rl-evals`, `customer-support`, `construction-trades`, `erp-operations`, `agent-trajectories`, `scientific-rd`, `robotics-embodied`, `geospatial-lidar`, `conversational-speech`, `recorded-calls`, `video-footage`, and `text-publications` (query via `qualify_purchase_fit`, `browse_pipeline_supply`, `/acquire/croissant.json`, or `/acquire/catalog.json`). Clinical patient records are excluded.
- **Licensable Evaluation, Training & Speech Datasets:** `https://aidata.broker/licensable-datasets` (plus `/check`, `/evaluation`, `/robotics`, `/agents`, `/reasoning`, `/speech`, `/languages`, `/model-outputs`, and the AB 2013 / EU AI Act training data sheet at `/documentation`; query via `check_dataset_licence`, `search_licensable_datasets`, and `check_training_datasets`).
- **Market Data Licence (Full API, CSV, JSON & MCP Access, $490/mo or $4,900/yr):** `https://aidata.broker/datasets` (verify table schemas and coverage first at `https://aidata.broker/datasets/verify`; direct Stripe Checkout, corporate invoice/W-9, or AWS Marketplace EDP billing: Market Data Licence `https://aws.amazon.com/marketplace/pp/prodview-6ax2seacf4qvw`, Closing Companies Feed `https://aws.amazon.com/marketplace/pp/prodview-sbfmi36iu67a2`, AI Dataset Licences & EU AI Act / AB 2013 Compliance Index `https://aws.amazon.com/marketplace/pp/prodview-2lgrrjyxpgpbw`).
- **Free Company Data Valuation & Buyer Introductions:** `https://aidata.broker/value`
- **Buyer Programme Directory:** `https://aidata.broker/buyers`

## Authentication & Licence
Connecting to `https://aidata.broker/mcp` requires no API key and returns all 23 read-only tools: pre-licensing purchase qualification (`qualify_purchase_fit`), dataset fit verification (`verify_dataset_fit`), anonymized supply pipeline (`browse_pipeline_supply`), commercial-licence verdicts (`check_dataset_licence`), AB 2013 / EU AI Act sheets (`check_training_datasets`), post-delivery entitlement and evaluation independence checks (`check_post_delivery_entitlement`, `check_eval_independence`), computed market rates, valuations, buyer terms, rulings, software export terms, and public sample rows. Pass `Authorization: Bearer <key>` from a Market Data Licence (`https://aidata.broker/datasets` or AWS Marketplace) to unlock every row across all 20 tables.
