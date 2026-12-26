"""Mount the fixture registry alongside the original read-only examples."""
import asyncio

from mcp import types
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server

from . import TOOLS, WRITES, Workbench


async def serve(reader):
    server = Server("Decision Trace Workbench")
    bench = Workbench()
    original = await reader.list_tools()
    tools = [types.Tool(name=name, description="In-memory exercise. " + spec["purpose"],
                        inputSchema=spec["inputSchema"],
                        annotations=types.ToolAnnotations(readOnlyHint=name not in WRITES,
                                                          destructiveHint=name in WRITES,
                                                          openWorldHint=False))
             for name, spec in TOOLS.items()]

    @server.list_tools()
    async def inventory():
        return [*original, *tools]

    @server.call_tool()
    async def invoke(name, arguments):
        if name in TOOLS:
            return bench.call(name, **arguments)
        return await reader.call_tool(name, arguments)

    async with stdio_server() as (rx, tx):
        await server.run(rx, tx, server.create_initialization_options())


def run(reader):
    asyncio.run(serve(reader))
