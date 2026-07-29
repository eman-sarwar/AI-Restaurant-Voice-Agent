"""
agent/test_phase1.py
Milestone acceptance test for Phase 1: Core Ordering Loop on Consolidated MCP Server.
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


async def run_phase1_test():
    mcp_url = os.getenv("N8N_MCP_URL", "http://localhost:5678/mcp-server/http")
    print(f"\n--- PHASE 1: Testing Consolidated MCP Server at {mcp_url} ---")

    async with sse_client(mcp_url) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            # 1. Verify registered tools
            tools = await session.list_tools()
            tool_names = [t.name for t in tools.tools]
            print(f"Registered tools on MCP server: {tool_names}")

            get_menu_tool = find_tool_name(tool_names, "get_menu")
            calc_total_tool = find_tool_name(tool_names, "calculate_total")
            confirm_order_tool = find_tool_name(tool_names, "confirm_order")
            place_order_tool = find_tool_name(tool_names, "place_order")

            if not all([get_menu_tool, calc_total_tool, confirm_order_tool, place_order_tool]):
                print(f"❌ Missing required tools on server. Found: {tool_names}")
                return False

            # 2. Test get_menu
            print(f"\n1. Testing '{get_menu_tool}'...")
            menu_res = await session.call_tool(get_menu_tool, {"language": "en"})
            menu_raw = menu_res.content[0].text
            print(f"   Menu Output: {menu_raw}")
            
            menu_data = json.loads(menu_raw)
            if isinstance(menu_data, list) and len(menu_data) > 0:
                menu_data = menu_data[0]

            if menu_data.get("isError"):
                print(f"❌ get_menu error: {menu_data.get('message')}")
                return False

            items = menu_data.get("items", [])
            if not items:
                print(f"❌ Error: Menu Sheet returned 0 available items.")
                return False

            target_item = items[0]
            target_id = target_item["item_id"]
            target_name = target_item["name"]
            target_price = target_item["price"]
            print(f"   Selected Item: ID='{target_id}', Name='{target_name}', Price={target_price}")

            # 3. Test calculate_total (passes items_json as JSON string)
            print(f"\n2. Testing '{calc_total_tool}' with item_id='{target_id}', qty=2...")
            items_payload_str = json.dumps([{"item_id": target_id, "qty": 2}])
            calc_res = await session.call_tool(calc_total_tool, {
                "items_json": items_payload_str
            })

            calc_raw = calc_res.content[0].text
            print(f"   Calculate Total Output: {calc_raw}")
            calc_data = json.loads(calc_raw)
            if isinstance(calc_data, list) and len(calc_data) > 0:
                calc_data = calc_data[0]

            if calc_data.get("isError"):
                print(f"❌ calculate_total error: {calc_data.get('message')}")
                return False

            # 4. Test Error Handling in calculate_total
            print(f"\n3. Testing error handling in '{calc_total_tool}' with invalid item_id...")
            invalid_payload_str = json.dumps([{"item_id": "INVALID_ITEM_999", "qty": 1}])
            err_calc_res = await session.call_tool(calc_total_tool, {
                "items_json": invalid_payload_str
            })

            err_raw = err_calc_res.content[0].text
            print(f"   Expected Error Output: {err_raw}")
            err_data = json.loads(err_raw)
            if isinstance(err_data, list) and len(err_data) > 0:
                err_data = err_data[0]

            if not (err_data.get("isError") and err_data.get("error") == "unknown_item"):
                print("❌ Error handling failed: calculate_total did not catch invalid item_id.")
                return False

            # 5. Test confirm_order
            print(f"\n4. Testing '{confirm_order_tool}'...")
            confirm_summary = f"2x {target_name}"
            total_amount = calc_data.get("total", target_price * 2)
            currency = calc_data.get("currency", "PKR")

            confirm_res = await session.call_tool(confirm_order_tool, {
                "items_summary": confirm_summary,
                "total": str(total_amount),
                "currency": currency
            })
            confirm_raw = confirm_res.content[0].text
            print(f"   Confirm Output: {confirm_raw}")
            confirm_data = json.loads(confirm_raw)
            if isinstance(confirm_data, list) and len(confirm_data) > 0:
                confirm_data = confirm_data[0]

            if confirm_data.get("isError"):
                print(f"❌ confirm_order error: {confirm_data.get('message')}")
                return False

            # 6. Test place_order (Writes to Orders and KitchenQueue tabs)
            print(f"\n5. Testing '{place_order_tool}' (Writing row to Google Sheets)...")
            place_res = await session.call_tool(place_order_tool, {
                "channel": "voice_en",
                "customer_ref": "+923001234567",
                "items_json": json.dumps([{"item_id": target_id, "qty": 2, "name": target_name}]),
                "total": str(total_amount)
            })
            place_raw = place_res.content[0].text
            print(f"   Place Order Output: {place_raw}")
            place_data = json.loads(place_raw)
            if isinstance(place_data, list) and len(place_data) > 0:
                place_data = place_data[0]

            if place_data.get("isError"):
                print(f"❌ place_order error: {place_data.get('message')}")
                return False

            print("\n==========================================================================")
            print("✅ PHASE 1 MILESTONE PASSED: Full ordering loop verified on real Google Sheet!")
            print("==========================================================================\n")
            return True


if __name__ == "__main__":
    success = asyncio.run(run_phase1_test())
    if not success:
        sys.exit(1)