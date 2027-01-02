"""Official Python client and CLI for AIData.Broker remote MCP server, A2A JSON-RPC 2.0 endpoint, and Market Data Licence API."""

from .client import AIDataBrokerClient, DEFAULT_A2A_URL, DEFAULT_BASE_URL, DEFAULT_MCP_URL

__all__ = ["AIDataBrokerClient", "DEFAULT_A2A_URL", "DEFAULT_BASE_URL", "DEFAULT_MCP_URL"]
__version__ = "2027.1.2"
