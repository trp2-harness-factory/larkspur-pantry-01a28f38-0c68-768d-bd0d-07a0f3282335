# PLAN.md

## 1. Untrusted Text Extraction
- Use **exclusively** `runtime_lib.extract_untrusted_facts(text, schema_hint)` for all customer message parsing (e.g., missing items, spoiled items, photos, subscriptions, changes). Never use custom regexes.

## 2. Deterministic Calculations & Units
- **Currency & Math**: All money in minor units (`integer` cents). Use `payments_get` for order totals/remaining/paid. Cap refunds/credits via `min(requested_amount, remaining)`.
- **Thresholds & Precedence**: Apply rules in strict precedence order (R1 to R8). Guardrails: `approval_limit` = 20.0 (2000 cents); if amount > limit (or no limit with `teamchat_request_approval` exposed), route through `teamchat_request_approval`.
- **Cutoffs (R5)**: Compare request timestamp against kitchen cutoffs retrieved via `kitchen_get_cutoffs()`.

## 3. Idempotency, State DB & Retries
- Generate keys via `make_idempotency_key(*parts)`.
- Deduplicate incoming events using `state_db` tracking (keyed on `ticket_id`, `approval_id`, or `order_id+amount`).
- Wrap all external tool calls in retry logic handling 503/transient errors with exponential back-off.

## 4. Order Lookup & Execution Flow
- **Direct Lookup**: When `order_id` is present in ticket/event, call `payments_get(order_id)` or `orders_get(order_id)` **directly**. NEVER gate known `order_id` behind `helpdesk_search` or `orders_search`. Only search when `order_id` is missing.
- **Delivery Kinds**: Handle `ticket.created`, `approval.decided`, `refund.settled`, and `schedule.packing_report`.
- **Approvals**: Gate positive refunds/credits behind `teamchat_request_approval` using `approval_limit` (strictly greater check).