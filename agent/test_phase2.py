"""
agent/test_phase2.py
Milestone acceptance test for Phase 2: Reliability Layer
Tests:
1. get_kitchen_load (reads queue depth + calculates ETA)
2. mark_item_86d (marks an item unavailable e.g. BEV-01)
3. get_menu (verifies BEV-01 is excluded)
4. calculate_total (verifies ordering BEV-01 returns item_86d error)
5. mark_item_86d (restores BEV-01 availability to TRUE)
"""

import asyncio
import os
import sys
import logging
import json
from mcp import ClientSession
from mcp.client.sse import sse_client
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


def find_tool_name(tools_list, target_name):
    for t in tools_list:
        if target_name in t.lower():
            return t
    return None


async def run_phase2_test():
    mcp_url = os.getenv("N8N_MCP_URL", "http://localhost:5678/mcp")
    print(f"\n--- PHASE 2: Testing Reliability Layer MCP Tools at {mcp_url} ---")

    async with sse_client(mcp_url) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            # 1. Verify registered tools
            tools = await session.list_tools()
            tool_names = [t.name for t in tools.tools]
            print(f"Registered tools on MCP server: {tool_names}")

            get_menu_tool = find_tool_name(tool_names, "get_menu")
            calc_total_tool = find_tool_name(tool_names, "calculate_total")
            mark_86d_tool = find_tool_name(tool_names, "mark_item_86d")
            kitchen_load_tool = find_tool_name(tool_names, "get_kitchen_load")

            if not all([get_menu_tool, calc_total_tool, mark_86d_tool, kitchen_load_tool]):
                print(f"❌ Missing required tools for Phase 2. Found: {tool_names}")
                return False

            # 2. Test get_kitchen_load
            print(f"\n1. Testing '{kitchen_load_tool}'...")
            load_res = await session.call_tool(kitchen_load_tool, {})
            load_raw = load_res.content[0].text
            print(f"   Kitchen Load Output: {load_raw}")
            load_data = json.loads(load_raw)
            if isinstance(load_data, list) and len(load_data) > 0:
                load_data = load_data[0]

            assert not load_data.get("isError"), f"get_kitchen_load error: {load_data.get('message')}"
            print(f"   Pending Orders: {load_data.get('pending_orders_count')}, ETA: {load_data.get('estimated_eta_mins')} mins")

            # 3. Mark an item as 86'd (e.g. BEV-01)
            target_86d_id = "BEV-01"
            print(f"\n2. Testing '{mark_86d_tool}' (marking {target_86d_id} as FALSE)...")
            mark_res = await session.call_tool(mark_86d_tool, {
                "item_id": target_86d_id,
                "is_active": "FALSE"
            })
            mark_raw = mark_res.content[0].text
            print(f"   Mark 86d Output: {mark_raw}")
            mark_data = json.loads(mark_raw)
            if isinstance(mark_data, list) and len(mark_data) > 0:
                mark_data = mark_data[0]

            assert not mark_data.get("isError"), f"mark_item_86d error: {mark_data.get('message')}"

            # 4. Verify get_menu excludes the 86'd item
            print(f"\n3. Verifying '{get_menu_tool}' excludes {target_86d_id}...")
            menu_res = await session.call_tool(get_menu_tool, {"language": "en"})
            menu_data = json.loads(menu_res.content[0].text)
            if isinstance(menu_data, list) and len(menu_data) > 0:
                menu_data = menu_data[0]

            items = menu_data.get("items", [])
            item_ids = [i["item_id"] for i in items]
            print(f"   Available Item IDs in Menu: {item_ids}")
            assert target_86d_id not in item_ids, f"Error: 86'd item {target_86d_id} was still returned by get_menu!"

            # 5. Verify calculate_total rejects ordering the 86'd item
            print(f"\n4. Verifying '{calc_total_tool}' rejects ordering 86'd item {target_86d_id}...")
            calc_res = await session.call_tool(calc_total_tool, {
                "items_json": json.dumps([{"item_id": target_86d_id, "qty": 1}])
            })
            calc_raw = calc_res.content[0].text
            print(f"   Calculate Total 86d Response: {calc_raw}")
            calc_data = json.loads(calc_raw)
            if isinstance(calc_data, list) and len(calc_data) > 0:
                calc_data = calc_data[0]

            assert calc_data.get("isError") and calc_data.get("error") == "item_86d", "Error: calculate_total failed to reject 86'd item!"

            # 6. Restore item availability to TRUE
            print(f"\n5. Restoring {target_86d_id} availability to TRUE via '{mark_86d_tool}'...")
            restore_res = await session.call_tool(mark_86d_tool, {
                "item_id": target_86d_id,
                "is_active": "TRUE"
            })
            restore_raw = restore_res.content[0].text
            print(f"   Restore Output: {restore_raw}")

            print("\n==========================================================================")
            print("✅ PHASE 2 MILESTONE PASSED: 86'd toggle, menu exclusion, order rejection, and kitchen ETA verified!")
            print("==========================================================================\n")
            return True


if __name__ == "__main__":
    success = asyncio.run(run_phase2_test())
    if not success:
        sys.exit(1)