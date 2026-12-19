"""Zero-dependency Streamable HTTP MCP client for AIData.Broker (https://aidata.broker/mcp)."""

from __future__ import annotations

import json
import os
import urllib.request
from typing import Any, Dict, List, Optional

DEFAULT_MCP_URL = "https://aidata.broker/mcp"
DEFAULT_BASE_URL = "https://aidata.broker"


class AIDataBrokerClient:
    """Read-only Python client for AIData.Broker market rates, buyer terms, deals, and valuations.

    Connect without an API key for computed market rates, buyer rules, court rulings,
    software export terms, dataset valuations, and public sample rows. Pass a Market Data
    Licence API key (https://aidata.broker/datasets) or set AIDATABROKER_API_KEY to query
    every row across all 18 structured tables.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        mcp_url: str = DEFAULT_MCP_URL,
        timeout: int = 30,
    ) -> None:
        self.api_key = api_key or os.environ.get("AIDATABROKER_API_KEY")
        self.mcp_url = mcp_url.rstrip("/")
        self.timeout = timeout
        self._req_id = 0

    def _rpc(self, method: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        self._req_id += 1
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "aidata-broker-python/2026.12.13",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        payload: Dict[str, Any] = {"jsonrpc": "2.0", "id": self._req_id, "method": method}
        if params is not None:
            payload["params"] = params
        req = urllib.request.Request(
            self.mcp_url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            raw = resp.read().decode("utf-8")
        # Support both JSON and SSE framed responses
        if raw.lstrip().startswith("event:") or raw.lstrip().startswith("data:"):
            for line in raw.splitlines():
                if line.startswith("data:"):
                    raw = line[5:].strip()
                    break
        data = json.loads(raw)
        if "error" in data:
            raise RuntimeError(f"MCP error: {data['error']}")
        return data.get("result", {})

    def list_tools(self) -> List[Dict[str, Any]]:
        """List all live MCP tools exposed by AIData.Broker."""
        return self._rpc("tools/list").get("tools", [])

    def call_tool(self, name: str, arguments: Optional[Dict[str, Any]] = None) -> Any:
        """Invoke any AIData.Broker MCP tool and return its parsed JSON payload when available."""
        res = self._rpc("tools/call", {"name": name, "arguments": arguments or {}})
        content = res.get("content", [])
        if content and isinstance(content[0], dict) and content[0].get("type") == "text":
            text = content[0].get("text", "")
            try:
                return json.loads(text)
            except ValueError:
                return text
        return res

    def get_market_rates(self, kind: Optional[str] = None) -> Any:
        """Return normalised market rate medians and ranges by kind and market side."""
        args = {"kind": kind} if kind else {}
        return self.call_tool("get_market_rates", args)

    def search_prices(self, query: Optional[str] = None, kind: Optional[str] = None, limit: int = 20) -> Any:
        """Search sourced public price observations (full rows with Market Data Licence)."""
        args: Dict[str, Any] = {"limit": limit}
        if query:
            args["query"] = query
        if kind:
            args["kind"] = kind
        return self.call_tool("search_prices", args)

    def find_buyers(self, kind: Optional[str] = None, query: Optional[str] = None) -> Any:
        """Find active AI training data buyer programmes and published terms."""
        args: Dict[str, Any] = {}
        if kind:
            args["kind"] = kind
        if query:
            args["query"] = query
        return self.call_tool("find_buyers", args)

    def search_deals(self, query: Optional[str] = None, limit: int = 20) -> Any:
        """Search disclosed AI data licensing deals."""
        args: Dict[str, Any] = {"limit": limit}
        if query:
            args["query"] = query
        return self.call_tool("search_deals", args)

    def check_software_terms(self, system: str) -> Any:
        """Check SaaS export and AI-training terms for a business system (e.g., Slack, Zendesk)."""
        return self.call_tool("check_software_terms", {"system": system})

    def value_data(self, kind: str, answers: Optional[Dict[str, Any]] = None) -> Any:
        """Estimate an indicative valuation range for a commercial dataset or company holding."""
        args: Dict[str, Any] = {"kind": kind}
        if answers:
            args["answers"] = answers
        return self.call_tool("value_data", args)

    def list_datasets(self) -> Any:
        """List all 18 structured tables, row counts, and Market Data Licence terms."""
        return self.call_tool("list_datasets", {})
