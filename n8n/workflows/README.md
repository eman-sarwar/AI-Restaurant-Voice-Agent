# n8n Workflows

One workflow per MCP tool, named to match exactly:

- `ping.json` — Phase 0 dummy tool, returns `{"ok": true}`. Build this first
  to prove the LiveKit agent can reach the n8n MCP server before anything
  else exists.
- `get_menu.json`
- `check_availability.json`
- `calculate_total.json`
- `confirm_order.json`
- `place_order.json`
- `get_kitchen_load.json`
- `mark_item_86d.json`
- `send_payment_link.json`
- `get_order_status.json`
- `update_menu_item.json` / `add_menu_item.json` / `remove_menu_item.json` (dashboard-facing, Phase 5)

Export each workflow as JSON into this folder after building it in the n8n UI
so they're version-controlled. Don't commit credentials — n8n keeps those in
its own credential store, not in the exported workflow JSON, but double check
each export before committing.
