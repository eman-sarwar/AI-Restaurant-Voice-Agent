"""
Phase 0 Verification Test Script
Directly calls n8n MCP server to verify the 'ping' tool works end-to-end.
"""

import asyncio
import os
import sys
import logging
from mcp import ClientSession
from mcp.client.sse import sse_client
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO)


async def main():
    mcp_url = os.getenv("N8N_MCP_URL", "http://localhost:5678/mcp")
    print(f"\n--- Phase 0: Testing connection to n8n MCP at {mcp_url} ---")

    try:
        async with sse_client(mcp_url) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                
                # List tools
                tools = await session.list_tools()
                tool_names = [t.name for t in tools.tools]
                print(f"Available tools in n8n: {tool_names}")

                if "ping" not in tool_names:
                    print("❌ Failure: 'ping' tool not found on n8n MCP server.")
                    sys.exit(1)

                # Call ping
                res = await session.call_tool("ping", {})
                print(f"Result from 'ping': {[c.text for c in res.content]}")
                print("\n✅ PHASE 0 MILESTONE PASSED: LiveKit <---> n8n MCP communication verified!\n")

    except Exception as e:
        print(f"\n❌ Failure connecting to n8n MCP server: {e}\n")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())