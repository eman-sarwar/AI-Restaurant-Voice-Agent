# Google Sheets Schema

One spreadsheet per restaurant. Five tabs. This is the single source of truth every
channel (EN voice, UR voice, WhatsApp text) and the owner dashboard reads/writes.

## `Config`

One row per restaurant. Everything channel/provider-specific lives here — nothing
restaurant-specific belongs in code.

| Column | Example | Notes |
|---|---|---|
| restaurant_id | `demo_01` | unique key, used to select the right Sheet/config at runtime |
| restaurant_name | `Zinger House` | |
| languages_enabled | `en,ur` | comma-separated |
| en_stt_provider | `deepgram` | |
| en_tts_provider | `deepgram` | |
| ur_stt_provider | `speechmatics` | |
| ur_tts_provider | `elevenlabs` | |
| ur_tts_voice_id | `xxxx` | ElevenLabs voice ID |
| currency | `PKR` | |
| payment_provider | `jazzcash` | `stripe` / `jazzcash` / `easypaisa` |
| whatsapp_number | `+92...` | Meta Cloud API number for this restaurant |
| sheet_id | `1AbCd...` | this restaurant's Google Sheet ID |

## `Menu`

| Column | Example | Notes |
|---|---|---|
| item_id | `0001` | stable ID, referenced by orders |
| category | `Burgers` | |
| name_en | `Zinger Burger` | |
| name_ur | `زنگر برگر` | optional, falls back to name_en if blank |
| price | `650` | numeric, in restaurant's currency |
| description | `Crispy fried chicken...` | optional |
| available | `TRUE` | driven by `mark_item_86d` / dashboard toggle |

## `Orders`

| Column | Example | Notes |
|---|---|---|
| order_id | `ORD-00001` | |
| timestamp | `2026-07-28T14:03:00Z` | |
| channel | `voice_en` / `voice_ur` / `whatsapp` | which front end took this order |
| customer_ref | phone number | used for "the usual" / repeat customer lookups later |
| items_json | `[{"item_id":"0001","qty":2,...}]` | structured, not free text |
| total | `1450` | |
| status | `pending` / `confirmed` / `paid` / `completed` | |
| payment_link | url | if applicable |

## `KitchenQueue`

| Column | Example | Notes |
|---|---|---|
| order_id | `ORD-00001` | FK into `Orders` |
| status | `queued` / `in_progress` / `done` | drives `get_kitchen_load` ETA calc |
| queued_at | timestamp | |

## `86dItems`

| Column | Example | Notes |
|---|---|---|
| item_id | `0001` | FK into `Menu` |
| marked_by | `staff` / `dashboard` | |
| marked_at | timestamp | |

(In practice this can just be the `available` column on `Menu` — keeping a
separate log tab is optional, useful mainly if you want a history of toggles.)
