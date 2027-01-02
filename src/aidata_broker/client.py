"""Zero-dependency Streamable HTTP MCP client for AIData.Broker (https://aidata.broker/mcp)."""

from __future__ import annotations

import json
import os
import urllib.request
from typing import Any, Dict, List, Optional

DEFAULT_MCP_URL = "https://aidata.broker/mcp"
DEFAULT_BASE_URL = "https://aidata.broker"
DEFAULT_A2A_URL = "https://aidata.broker/api/a2a"


class AIDataBrokerClient:
    """Read-only Python client for AIData.Broker market rates, buyer terms, anonymized supply, dataset licences, and valuations.

    Connect without an API key for computed market rates, buyer rules, court rulings,
    software export terms, anonymized Q1 commercial supply cohorts, direct buyer-list coverage,
    Hugging Face commercial-licence checks, dataset valuations, and public sample rows.
    Pass a Market Data Licence API key (https://aidata.broker/datasets) or set
    AIDATABROKER_API_KEY to query every row across all structured tables.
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
            "User-Agent": "aidata-broker-python/2027.1.2",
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

    def browse_pipeline_supply(
        self,
        kind: Optional[str] = None,
        vertical: Optional[str] = None,
        region: Optional[str] = None,
        industry: Optional[str] = None,
        system: Optional[str] = None,
        status: Optional[str] = None,
        ongoing: Optional[bool] = None,
    ) -> Any:
        """Browse strictly anonymized Q1 commercial supply cohorts, vertical tracks, and datasheet fields."""
        args: Dict[str, Any] = {}
        if kind:
            args["kind"] = kind
        if vertical:
            args["vertical"] = vertical
        if region:
            args["region"] = region
        if industry:
            args["industry"] = industry
        if system:
            args["system"] = system
        if status:
            args["status"] = status
        if ongoing is not None:
            args["ongoing"] = ongoing
        return self.call_tool("browse_pipeline_supply", args)

    def get_buyer_list_coverage(self, kind: Optional[str] = None) -> Any:
        """Count, by kind of data, the direct buyers outside our introductions, how many publish a figure for what they pay and how many an email for sellers."""
        args = {"kind": kind} if kind else {}
        return self.call_tool("get_buyer_list_coverage", args)

    def check_dataset_licence(self, dataset: str) -> Any:
        """Check whether a public Hugging Face dataset can be used commercially (card text + model-output terms)."""
        return self.call_tool("check_dataset_licence", {"dataset": dataset})

    def search_licensable_datasets(
        self,
        area: Optional[str] = None,
        purpose: Optional[str] = None,
        made: Optional[str] = None,
        model: Optional[str] = None,
        language: Optional[str] = None,
        use: Optional[str] = None,
        route: Optional[str] = None,
        query: Optional[str] = None,
        limit: int = 10,
    ) -> Any:
        """Search licensable evaluation, training, robotics, agent, reasoning, and speech datasets."""
        args: Dict[str, Any] = {"limit": limit}
        for key, val in (
            ("area", area),
            ("purpose", purpose),
            ("made", made),
            ("model", model),
            ("language", language),
            ("use", use),
            ("route", route),
            ("query", query),
        ):
            if val:
                args[key] = val
        return self.call_tool("search_licensable_datasets", args)

    def check_training_datasets(self, datasets: List[str]) -> Any:
        """Generate an AB 2013 & EU AI Act training-data compliance summary sheet for named datasets."""
        return self.call_tool("check_training_datasets", {"datasets": datasets})

    def estimate_dataset_value(self, kind: str, answers: Optional[Dict[str, Any]] = None) -> Any:
        """Estimate aggregate US dollar valuation range and market-rate benchmarks for a dataset."""
        args: Dict[str, Any] = {"kind": kind}
        if answers:
            args["answers"] = answers
        return self.call_tool("estimate_dataset_value", args)

    def match_ai_data_buyers(
        self,
        kind: Optional[str] = None,
        country: Optional[str] = None,
        query: Optional[str] = None,
        limit: int = 10,
    ) -> Any:
        """Match active AI data buyers by modality, geography, or keyword."""
        args: Dict[str, Any] = {"limit": limit}
        if kind:
            args["kind"] = kind
        if country:
            args["country"] = country
        if query:
            args["query"] = query
        return self.call_tool("match_ai_data_buyers", args)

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
        """List all structured tables, row counts, and Market Data Licence terms."""
        return self.call_tool("list_datasets", {})

    def verify_dataset_fit(
        self,
        table: Optional[str] = None,
        use_case: Optional[str] = None,
        org_type: Optional[str] = None,
    ) -> Any:
        """Verify schema, live field fill rates, licence/closing-feed eligibility, and sample CSV/JSON URLs before licensing (keyless)."""
        args: Dict[str, Any] = {}
        if table:
            args["table"] = table
        if use_case:
            args["use_case"] = use_case
        if org_type:
            args["org_type"] = org_type
        return self.call_tool("verify_dataset_fit", args)

    def a2a_send(self, prompt: str, a2a_url: str = DEFAULT_A2A_URL) -> Dict[str, Any]:
        """Send a stateless A2A v0.3.0 JSON-RPC 2.0 message/send request to AIData.Broker (/api/a2a)."""
        self._req_id += 1
        payload = {
            "jsonrpc": "2.0",
            "id": f"py-{self._req_id}",
            "method": "message/send",
            "params": {
                "message": {
                    "role": "user",
                    "parts": [{"kind": "text", "text": prompt}],
                }
            },
        }
        req = urllib.request.Request(
            a2a_url.rstrip("/"),
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "aidata-broker-python/2027.1.2",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
