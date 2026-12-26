"""Exercise every catalogue entry through the MCP Python SDK."""
import asyncio
import importlib.util
import sys
import unittest
from pathlib import Path

from workbench import TOOLS, WRITES
from workflow import workflow


@unittest.skipUnless(importlib.util.find_spec("mcp"), "Install requirements.txt to test MCP")
class ProtocolTests(unittest.IsolatedAsyncioTestCase):
    async def test_complete_replay(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        target = Path(__file__).resolve().parents[1] / "server.py"
        spec = StdioServerParameters(command=sys.executable, args=[str(target), "--workbench"])
        async with asyncio.timeout(90), stdio_client(spec) as streams:
            async with ClientSession(*streams) as client:
                await client.initialize()
                inventory = {t.name: t for t in (await client.list_tools()).tools}
                self.assertEqual(len(inventory), 70)
                for name, spec in TOOLS.items():
                    self.assertEqual(inventory[name].inputSchema, spec["inputSchema"])
                    self.assertEqual(inventory[name].annotations.readOnlyHint, name not in WRITES)
                verdict = await client.call_tool("trace_decision", dict(topic="mobile",
                    scope="network", as_of="2026-04-09"))
                self.assertEqual(verdict.structuredContent["verdict"], "allow")
                flow = workflow()
                seen = set()
                result = None
                while True:
                    try:
                        name, arguments = flow.send(result)
                    except StopIteration:
                        break
                    response = await client.call_tool(name, arguments)
                    self.assertFalse(response.isError, (name, response.content))
                    result = response.structuredContent
                    self.assertEqual(result["mode"], "fixture")
                    seen.add(name)
                self.assertEqual(seen, set(TOOLS))
                self.assertEqual(result["counts"]["versions"], 3)
                for name, args in [("read_mail", {}), ("scan_documents", {"root": ".."}),
                                   ("forget", {"memory_id": 1, "reason": "x", "extra": 1})]:
                    self.assertTrue((await client.call_tool(name, args)).isError)
