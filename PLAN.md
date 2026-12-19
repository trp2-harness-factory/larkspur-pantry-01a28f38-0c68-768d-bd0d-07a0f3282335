```markdown
# ENGINEERING PLAN — Larkspur Pantry

## 1. Untrusted Text Extraction
- Use `runtime_lib.extract_untrusted_facts(text, schema_hint)` for all customer message parsing (e.g., missing/damaged items, new address, photo availability, specific amounts/allergens).
- **NEVER** use hand-rolled regexes for financial amounts, dates, or item extraction.

## 2. Deterministic Logic & Math
- **Dates & Times:** Use `days_since(timestamp)` for 7-day missing/damaged window (`R3`) and check 48-hour delivery cutoff using `kitchen_get_cutoffs()` (`R2`).
- **Caps & Math:** Always cap financial adjustments using `min(requested_amount, remaining_balance)` from `payments_get`. Ensure exact integer cents unit conversion when passing `amount` to `payments_refund` or `payments_issue_credit`.
- **Precedence:** Apply rules strictly by precedence (Allergens `100` > Box Changes `90` > Issue Window `80` > Missing Items `70` > Spoiled Items `60` > Address Change `26` > Default Approval `1`).

## 3. Idempotency & State Management
- Use `make_idempotency_key(ticket_id, action_type, details_hash)` for all write actions (`helpdesk_reply`, `helpdesk_merge`, `orders_update_address`, `subscription_*`, `payments_*`, `teamchat_request_approval`).
- Track processed events and approvals in `state_db` to prevent duplicate processing on retries and handle 503 errors gracefully with exponential backoff.

## 4. Order Lookup & Delivery Handling
- **Direct Lookup:** When `order_id` is present in the webhook payload or ticket context, call `payments_get(order_id)` or `orders_get(order_id)` directly. **NEVER** gate a known `order_id` behind search tools.
- **Search Fallback:** Only call `helpdesk_search` or `orders_search` when `order_id` is completely missing.
- **Delivery Kinds:**
  - `ticket.created`: Fetch ticket, extract facts, apply policies, reply, and set status.
  - `approval.decided`: Resume pending financial workflows upon approval or reject/close if denied.
  - `refund.settled`: Record settlement status in `state_db` and notify customer.
  - `schedule.packing_report`: Aggregate and file via `kitchen_file_packing_report`.
- **Financial Approvals:** Since `approval_limit` is `0.0` with `strictly_greater: true`, **ALL** positive refunds and credits (`amount > 0`) must be gated behind `teamchat_request_approval` in channel `#approvals` prior to executing payment tools.
```