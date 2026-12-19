```markdown
# PLAN.md

## 1. Untrusted Text Extraction
- Use `runtime_lib.extract_untrusted_facts(text, schema_hint)` for all user messages (e.g., photo presence, claimed missing items/prices, allergen notes). NEVER use hand-rolled regex.

## 2. Deterministic Logic & Math
- **Dates & Times**: Calculate cutoffs using Python `datetime` and `days_since`. Cutoffs: Tuesday boxes close Sunday 18:00, Thursday boxes Tuesday 12:00, Saturday boxes Thursday 18:00.
- **Caps & Amounts**: Use integer cents. Refund/credit amounts: `min(requested_amount, remaining_balance)`.
- **Precedence**: Evaluate rules in defined precedence order (R1 to R8).
- **Allergens**: Cross-check subscription allergens before swapping or packing.

## 3. Idempotency, State & Retries
- Generate keys: `idempotency_key = runtime_lib.make_idempotency_key("action_name", entity_id, salt)`
- Use `state_db` to track ticket processing state and avoid duplicate actions.
- Wrap all tool calls in retry blocks handling 503 errors and transient network exceptions.

## 4. Order Lookup & Gating
- Direct Lookup: Use `payments_get(order_id)` or `orders_get(order_id)` when `order_id` is present on the ticket. NEVER gate a known `order_id` behind search tools (`helpdesk_search` / `orders_search`).
- **Approvals**: Gate refunds/credits behind `teamchat_request_approval`. Use `approval_limit` ($20.00 / 2000 cents, strictly greater) and `approval_channel` (`accounts` or `#office-orders` if `office-` prefix).
```