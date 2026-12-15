"""Read-only MCP tools for the Agent knowledge wiki."""
from typing import Annotated

from mcp.server import MCPServer
from mcp.types import ToolAnnotations
from pydantic import Field

from wiki import read_source, search


server = MCPServer("agent-knowledge")
read_only = ToolAnnotations(readOnlyHint=True, destructiveHint=False)


@server.tool(annotations=read_only)
def search_topics(query: str, limit: Annotated[int, Field(ge=1, le=50)] = 10) -> dict:
    """Search technical topics by keyword and return titles and repository paths."""
    return {"topics": search(query, limit)}


@server.tool(annotations=read_only)
def read_source_version(
    source_version_id: str, start: int = 1, end: int = 80
) -> dict:
    """Read up to 200 lines of an archived source after verifying its SHA-256."""
    return read_source(source_version_id, start, end)


if __name__ == "__main__":
    server.run(transport="stdio")
