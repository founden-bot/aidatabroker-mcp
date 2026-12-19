# AIData.Broker Agent & MCP Guide

AIData.Broker (`https://aidata.broker`) is an institutional broker and market-data authority for commercial AI training data licensing.

## Machine Discovery Endpoints
- **Remote MCP Server (Streamable HTTP):** `https://aidata.broker/mcp` (alias: `https://aidata.broker/api/mcp`)
- **A2A Agent Card:** `https://aidata.broker/.well-known/agent-card.json`
- **MCP Discovery Card:** `https://aidata.broker/.well-known/mcp.json`
- **RFC 9727 API Catalog:** `https://aidata.broker/.well-known/api-catalog`
- **OpenAPI Spec:** `https://aidata.broker/datasets/openapi.json`
- **Croissant Metadata:** `https://aidata.broker/datasets/croissant.json`
- **LLMs Index:** `https://aidata.broker/llms.txt` and `https://aidata.broker/llms-full.txt`
- **Aggregate Price Rates JSON:** `https://aidata.broker/rates/summary.json`

## Core Surfaces
- **Enterprise AI-Lab Dataset Sourcing (Free Request):** `https://aidata.broker/acquire`
- **Market Data Licence (Full API, CSV, JSON & MCP Access, $490/mo or $4,900/yr):** `https://aidata.broker/datasets`
- **Free Company Data Valuation & Buyer Introductions:** `https://aidata.broker/value`
- **Buyer Programme Directory (47 Active Programmes):** `https://aidata.broker/buyers`

## Authentication & Licence
Connecting to `https://aidata.broker/mcp` requires no API key and returns all computed market rates, valuations, buyer rules, rulings, and a public selection of price/deal/vendor rows. Pass `Authorization: Bearer <key>` from a Market Data Licence (`https://aidata.broker/datasets`) to unlock every row across all 18 tables.
