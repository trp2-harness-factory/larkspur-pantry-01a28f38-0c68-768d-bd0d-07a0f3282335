```markdown
# PLAN.md - Larkspur Pantry App

## 1. Untrusted Text Extraction
- Use `runtime_lib.extract_untrusted_facts(text, schema_hint)` for all customer messages (complaints, missing/spoiled items, cancellation/pause/skip/swap/address requests).
- **NEVER** use regex for extracting amounts, meal names, or items.

## 2. Deterministic Logic & Math
- **Dates & Cutoffs**: Use `runtime_lib.days_since` and `kitchen_get_cutoffs` to evaluate packing cutoffs (Tuesday boxes: Sunday 18:00, Thursday boxes: Tuesday 18:00, Saturday boxes: Thursday 18:00). If after cutoff, apply to the following week/box.
- **Amounts & Caps**: Always use integer minor units (cents). Cap refunds/credits via `min(requested_amount, remaining)` using `payments_get`.
- **Precedence & Rules**: Implement missing item refunds (R1), spoiled items with photo credit (R2), photo requests without photo (R3), ticket merging (R4), cutoff logic (R5), office customer routing to `#office-orders` (R6), and allergen validation (R7).

## 3. Idempotency & Error Handling
- Generate robust idempotency keys via `runtime_lib.make_idempotency_key(...)`.
- Track processed events/tickets in `state_db` to prevent duplicate handling.
- Wrap all external service calls with automatic retries on HTTP 503 / temporary failures.

## 4. API Calls & Approvals
- **Direct Order Lookup**: When `order_id` is present in the ticket, directly call `payments_get` / `orders_get`. **NEVER** call `helpdesk_search` or `orders_search` if `order_id` is already known.
- **Approvals**: Since `approval_limit` is `0.0` and strictly greater is true, **ALL** positive refunds/credits must be gated behind `teamchat_request_approval`. Use channel `#office-orders` if customer ID starts with `office-`, otherwise use the default channel.
- **Delivery Kinds**: Handle `ticket.created`, `approval.decided`, `refund.settled`, and `schedule.packing_report`.
```