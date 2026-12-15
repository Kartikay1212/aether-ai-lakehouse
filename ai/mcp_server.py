"""Local stdio MCP server; only predefined analytics tools are exposed."""
import os
from mcp.server.fastmcp import FastMCP
from ai.agent import query_tool, retrieve
server=FastMCP("aether")
@server.tool()
def analytics(metric: str) -> list[dict]:
    """Read revenue, quality, quarantine or history from the configured database."""
    return query_tool(os.environ.get("AETHER_DB","aether.db"),metric)
@server.tool()
def search_runbook(question: str) -> list[dict]:
    """Retrieve relevant runbook excerpts."""
    return retrieve(question)
if __name__=="__main__":
    server.run(transport="stdio")
