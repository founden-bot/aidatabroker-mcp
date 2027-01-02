# AIData.Broker Technical Documentation

**[AIData.Broker](https://aidata.broker)** is a broker for companies selling their data and a primary-sourced market intelligence platform for AI training data licensing.

## What You Can Do Today

### For AI Labs, ML Engineering, Compliance & Valuation Teams
- **Verify exact CSV/JSON table schemas and live field fill rates before licensing (free, keyless):** [aidata.broker/datasets/verify](https://aidata.broker/datasets/verify)
- **Self-serve Market Data Licence ($490/month or $4,900/year per organisation, instant Stripe Checkout):** Unlock all 20 structured tables (1,879+ sourced price observations, 149+ disclosed licensing deals, 785 audited commercial datasets, SEC acquired-data comparables, buyer programmes, and court rulings) as CSV, JSON, Bearer REST API, and MCP at [aidata.broker/datasets](https://aidata.broker/datasets)
- **Check any public Hugging Face dataset for commercial AI training rights (free):** [aidata.broker/licensable-datasets/check](https://aidata.broker/licensable-datasets/check)
- **Audit California AB 2013 & EU AI Act Article 53(1)(d) training data documentation:** [aidata.broker/licensable-datasets/documentation](https://aidata.broker/licensable-datasets/documentation)
- **Source rights-cleared proprietary commercial datasets (free buyer intake, anonymous until mutual NDA):** [aidata.broker/acquire/verified](https://aidata.broker/acquire/verified)

### For Companies With Proprietary Data
- **Free company dataset valuation (no upload required):** [aidata.broker/value](https://aidata.broker/value)
- **One-click introductions to matching AI data buyers ($0 fee to the data owner):** Matching referral partners deal with the owner directly and pay AIData.Broker out of their own budget.
- **Offline local archive readiness checkers (zero network upload):** `pip install aidata-broker`

## Programmatic Access (Zero Auth for Public Selections)

| Surface | Endpoint / Install |
| --- | --- |
| Remote MCP Server (23 read-only tools) | `https://aidata.broker/mcp` (`broker.aidata/market` v2027.1.2) |
| A2A JSON-RPC 2.0 Agent (`v0.3.0`) | `https://aidata.broker/api/a2a` (`/.well-known/agent-card.json`) |
| Python CLI & SDK (PyPI) | `pip install aidata-broker` (`v2027.1.2`) |
| Universal Agent Skill | `npx skills add founden-bot/aidatabroker-mcp` |
| Pre-licensing Schema & Sample API | `GET https://aidata.broker/api/datasets/verify` |
| OpenAPI 3.1 Specification | `https://aidata.broker/datasets/openapi.json` |
| MLCommons Croissant 1.0 Feed | `https://aidata.broker/acquire/croissant.json` |
| Machine-Readable LLM Index | `https://aidata.broker/llms.txt` (and `/llms.txt` on this docs site) |
