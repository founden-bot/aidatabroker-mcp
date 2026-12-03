#!/usr/bin/env node
/**
 * Zero-dependency Streamable HTTP example for the AIData.Broker remote MCP server.
 * Run: node examples/query-mcp.mjs
 */

const ENDPOINT = "https://aidata.broker/mcp";

async function mcpCall(method, params = {}, id = 1) {
  const headers = {
    "Content-Type": "application/json",
    Accept: "application/json, text/event-stream",
  };
  if (process.env.AIDATABROKER_API_KEY) {
    headers.Authorization = `Bearer ${process.env.AIDATABROKER_API_KEY}`;
  }
  const res = await fetch(ENDPOINT, {
    method: "POST",
    headers,
    body: JSON.stringify({ jsonrpc: "2.0", id, method, params }),
  });
  if (!res.ok) throw new Error(`HTTP ${res.status}: ${await res.text()}`);
  const text = await res.text();
  if (text.trim().startsWith("{")) return JSON.parse(text);
  const dataLine = text.split("\n").find((l) => l.startsWith("data:"));
  return dataLine ? JSON.parse(dataLine.slice(5).trim()) : text;
}

const init = await mcpCall("initialize", {
  protocolVersion: "2025-03-26",
  capabilities: {},
  clientInfo: { name: "aidatabroker-example", version: "1.0.0" },
}, 1);
console.log("Server:", init?.result?.serverInfo);

const rates = await mcpCall("tools/call", {
  name: "get_market_rates",
  arguments: { kind: "company-records" },
}, 2);
console.log("Market rates:", JSON.stringify(rates?.result?.content ?? rates, null, 2).slice(0, 1200));
