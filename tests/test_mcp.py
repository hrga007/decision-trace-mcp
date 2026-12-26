"""Integration test over a real local stdio transport. No model or keys required."""
import importlib.util
import sys
import unittest
from pathlib import Path


@unittest.skipUnless(importlib.util.find_spec("mcp"), "Install requirements.txt to test MCP")
class ProtocolTests(unittest.IsolatedAsyncioTestCase):
    async def test_stdio(self):
        import asyncio
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        target = Path(__file__).resolve().parents[1] / "server.py"
        spec = StdioServerParameters(command=sys.executable, args=[str(target)])
        async with asyncio.timeout(60), stdio_client(spec) as streams:
            async with ClientSession(*streams) as client:
                await client.initialize()
                tools = (await client.list_tools()).tools
                self.assertEqual({t.name for t in tools}, {"trace_decision", "compare_decisions", "verify_quote", "review_topic", "review_eudi_case"})
                eudi = await client.call_tool("review_eudi_case", {"case": "registration", "as_of": "2026-08-10"})
                self.assertEqual(eudi.structuredContent["classification"], "amendment_published")
                self.assertTrue(all(t.annotations.readOnlyHint for t in tools))
                query = dict(topic="mobile", scope="network")
                response = await client.call_tool("trace_decision", {**query, "as_of": "2026-04-04"})
                self.assertFalse(response.isError)
                self.assertEqual(response.structuredContent["verdict"], "conflict")
                review = await client.call_tool("review_topic", {**query, "as_of": "2026-03-17"})
                self.assertEqual(review.structuredContent["perspectives"][-1]["record"], "R14")
                delta = await client.call_tool("compare_decisions",
                    {**query, "before": "2026-04-04", "after": "2026-04-09"})
                self.assertTrue(delta.structuredContent["changed"])
                changes = {r["record"]: r for r in delta.structuredContent["delta"]}
                self.assertEqual(changes["R09"]["withdrawn_by"], "R10")
                correction = await client.call_tool("compare_decisions",
                    {**query, "before": "2026-03-16", "after": "2026-03-17"})
                self.assertFalse(correction.structuredContent["basis_changed"])
                self.assertEqual(correction.structuredContent["delta"][0]["kind"], "proposal")
                result = await client.call_tool("verify_quote", {"source": "BOARD-1", "quote": "all branches"})
                self.assertFalse(result.structuredContent["exact"])
                invalid = await client.call_tool("trace_decision", {**query, "as_of": "yesterday"})
                self.assertTrue(invalid.isError)
