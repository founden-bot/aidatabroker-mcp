"""Official Python client and CLI for AIData.Broker remote MCP server and Market Data Licence API."""

from .client import AIDataBrokerClient, DEFAULT_BASE_URL, DEFAULT_MCP_URL

__all__ = ["AIDataBrokerClient", "DEFAULT_BASE_URL", "DEFAULT_MCP_URL"]
__version__ = "2026.12.27"
