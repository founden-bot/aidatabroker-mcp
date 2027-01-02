# Remote MCP Server, A2A JSON-RPC 2.0 & Framework SDKs

Connect any coding agent, AI assistant, or Python/TypeScript workflow directly to AIData.Broker with zero local server setup.

## 1. Remote MCP Server (`https://aidata.broker/mcp`)

Published in the Official MCP Registry as `broker.aidata/market` (`v2027.1.2`, 23 read-only tools). Public selections work keyless; pass `Authorization: Bearer adb_...` from a [Market Data Licence](https://aidata.broker/datasets) to query every row across all 20 tables.

- **Claude Code:** `claude mcp add --transport http aidatabroker https://aidata.broker/mcp`
- **Codex CLI:** `codex mcp add aidatabroker --url https://aidata.broker/mcp`
- **Gemini CLI Extension:** `gemini extensions install https://github.com/founden-bot/aidatabroker-mcp`
- **Universal Agent Skill (`skills.sh`):** `npx skills add founden-bot/aidatabroker-mcp`

## 2. A2A JSON-RPC 2.0 Endpoint (`https://aidata.broker/api/a2a`)

Discoverable at `https://aidata.broker/.well-known/agent-card.json` (`protocolVersion: 0.3.0`, transport `JSONRPC`):

```bash
curl -sS -X POST https://aidata.broker/api/a2a \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":"1","method":"message/send","params":{"message":{"role":"user","parts":[{"kind":"text","text":"What commercial AI training datasets and pricing benchmarks are available?"}]}}}'
```

## 3. Ready-to-Run AI Framework Cookbooks

All cookbooks live in [`founden-bot/aidatabroker-mcp/examples`](https://github.com/founden-bot/aidatabroker-mcp/tree/main/examples):

- **CrewAI (`MCPServerHTTP`):** `examples/crewai-dataset-sourcing.py`
- **PydanticAI (`MCPServerStreamableHTTP`):** `examples/pydantic-ai-ab2013-audit.py`
- **LlamaIndex (`BasicMCPClient` + `McpToolSpec`):** `examples/llamaindex-mcp-buyer.py`
- **Vercel AI SDK (TypeScript `@ai-sdk/mcp`):** `examples/vercel-ai-sdk-mcp.ts`
- **LangChain (`langchain-mcp-adapters`):** `examples/langchain-buyer-tools.py`
- **Google Gemini ADK:** `examples/gemini-adk-mcp.py`
- **Anthropic Claude Python SDK:** `examples/anthropic-claude-mcp.py`
- **OpenAI Agents SDK:** `examples/openai-agents-mcp.py`
- **A2A JSON-RPC 2.0 Python Client:** `examples/a2a-jsonrpc-buyer.py`
