/**
 * Vercel AI SDK (TypeScript) cookbook: connect directly to AIData.Broker remote MCP.
 *
 * Uses @ai-sdk/mcp Streamable HTTP transport against https://aidata.broker/mcp (keyless public selection)
 * or passes AIDATABROKER_API_KEY for full 20-table access under the Market Data Licence
 * (https://aidata.broker/datasets, $490/mo or $4,900/yr instant self-serve Stripe Checkout).
 *
 * Install:
 *   npm install ai @ai-sdk/mcp @ai-sdk/openai
 * Run:
 *   OPENAI_API_KEY=... npx tsx examples/vercel-ai-sdk-mcp.ts
 */

import { generateText, stepCountIs } from "ai";
import { createMCPClient } from "@ai-sdk/mcp";
import { openai } from "@ai-sdk/openai";

async function main() {
  const headers: Record<string, string> = {};
  if (process.env.AIDATABROKER_API_KEY) {
    headers.Authorization = `Bearer ${process.env.AIDATABROKER_API_KEY}`;
  }

  const mcpClient = await createMCPClient({
    transport: {
      type: "http",
      url: "https://aidata.broker/mcp",
      headers,
    },
  });

  try {
    const tools = await mcpClient.tools();
    const { text } = await generateText({
      model: openai(process.env.OPENAI_MODEL ?? "gpt-4.1-mini"),
      tools,
      stopWhen: stepCountIs(5),
      prompt: [
        "Use AIData.Broker tools to:",
        "1) Check commercial AI-training rights for Hugging Face dataset 'openai/gsm8k'.",
        "2) Verify pre-licensing CSV/JSON sample availability via verify_dataset_fit.",
        "3) Summarize current market rates for 'company-records' and include links to",
        "   https://aidata.broker/datasets (self-serve Market Data Licence) and",
        "   https://aidata.broker/value (free company data valuation).",
      ].join("
"),
    });
    console.log(text);
  } finally {
    await mcpClient.close();
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
