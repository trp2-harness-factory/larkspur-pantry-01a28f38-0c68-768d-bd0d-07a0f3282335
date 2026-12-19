# Product Mold: larkspur-pantry-01a28f38-0c68-768d-bd0d-07a0f3282335 (v1)

- **Client:** Larkspur Pantry
- **Order ID:** `larkspur-order-1`
- **Run ID:** `01a28f38-0c68-768d-bd0d-07a0f3282335`
- **Virtual Now:** `2026-03-08T18:00:00Z`

## Overview
Mold JSON specification for Larkspur Pantry box desk handling customer service tickets, subscriptions, and payments.

## Communication / Output Style
Professional, polite, and concise customer support responses adhering to company policies.

## Success Metrics
- [CLIENT] **Tickets Handled End-to-End**: 100% *(Source: `request_text`; Reason: Requested in the main brief to handle tickets end to end.)*

## Services Used
- `helpdesk_get_ticket` (read-only): One helpdesk ticket: customer, order id, channel, text and status, its reply count — Returns ticket details or error if not found.
- `helpdesk_merge` (mutating, idempotency_key required): Merge a duplicate ticket into another; the duplicate is closed and takes no more replies. — Fails if ticket IDs are invalid.
- `helpdesk_reply` (mutating, idempotency_key required): Send the customer a reply on a ticket. — Fails if ticket is merged or closed.
- `helpdesk_search` (read-only): Ids of the tickets for an order id or a customer id. — Returns list of ticket IDs.
- `helpdesk_set_status` (mutating, idempotency_key required): Set a ticket's status: open, pending, solved or closed. — Fails on invalid status transitions.
- `kitchen_file_packing_report` (mutating, idempotency_key required): File the weekly packing report for a week. — Fails if week format is invalid.
- `kitchen_get_cutoffs` (read-only): The packing cutoff of every delivery day and kitchen timezone. — Returns cutoff information.
- `orders_get` (read-only): One order details including customer, total, delivered_at. — Returns order or error.
- `orders_get_subscription` (read-only): One subscription details. — Returns subscription or error.
- `orders_search` (read-only): Ids of a customer's orders. — Returns order IDs.
- `orders_update_address` (mutating, idempotency_key required): Change the delivery address of an order. — Fails if order is already delivered or cutoff passed.
- `payments_get` (read-only): Paid, refunded, credited and remaining amounts of an order. — Returns payment ledger status.
- `payments_issue_credit` (mutating, idempotency_key required): Give store credit against an order. — Needs team review/approval.
- `payments_refund` (mutating, idempotency_key required): Refund part or all of an order to the card. — Refused above remaining amount or without approval.
- `policy_list` (read-only): List public policy pages. — Returns policy pages.
- `policy_read` (read-only): Read one public policy page. — Returns policy text.
- `subscription_cancel` (mutating, idempotency_key required): Cancel a subscription. — Needs review.
- `subscription_pause` (mutating, idempotency_key required): Pause a subscription until a week. — Needs review.
- `subscription_skip` (mutating, idempotency_key required): Skip a subscription's box for one week. — Needs review.
- `subscription_swap` (mutating, idempotency_key required): Swap a meal in a subscription's next box. — Needs review.
- `teamchat_get_approval` (read-only): Get one approval request and its status. — Returns approval status.
- `teamchat_post` (mutating, idempotency_key required): Post a message to a team chat channel. — Fails if channel is invalid.
- `teamchat_request_approval` (mutating, idempotency_key required): Ask the approver to approve an amount for a subject. — Fails if parameters are invalid.

## Delivery Event Kinds
- [CLIENT] `ticket.created` (standard): A new customer support ticket has been created. *(Source: `scenario_brief`; Reason: Specified in the scenario brief for live ticket delivery.)*
- [CLIENT] `approval.decided` (standard): An approval request has been decided. *(Source: `scenario_brief`; Reason: Specified in scenario brief for webhook delivery.)*
- [CLIENT] `refund.settled` (standard): A refund has been successfully settled. *(Source: `scenario_brief`; Reason: Specified in scenario brief for webhook delivery.)*
- [CLIENT] `schedule.packing_report` (standard): Weekly trigger to file the kitchen packing report. *(Source: `scenario_tools:kitchen_file_packing_report`; Reason: The kitchen packing-report tool is exposed, so the schedule event must be handled.)*

## Rules
- **R6 (Default Approval Fallback)** [DEFAULT] *(precedence 1)*: If Any positive payment or financial adjustment amount > 0 -> Require teamchat_request_approval before calling payment tools | Formula: `amount > 0 -> request_approval`. *(Source: `default`; Reason: Fail-closed safety default as no explicit numeric auto-approval threshold was stated.)*
- **R_ADDRESS_CHANGE (Delivery address change)** [CLIENT] *(precedence 26)*: If Customer asks to change the delivery address -> Update the order address with orders_update_address | Formula: `address change -> orders_update_address`. *(Source: `request_text`; Reason: The client request includes address changes.)*
- **R5 (Spoiled Items Remedy)** [CLIENT] *(precedence 60)*: If An item is reported spoiled -> Issue store credit for the meal if a photo is provided; if no photo, ask for one and move no money | Formula: `if has_photo: issue_credit(meal.price) else: ask_for_photo()`. *(Source: `conversation:q1 (aoife)`; Reason: Confirmed by Aoife in the transcript requiring photo proof for store credit.)*
- **R4 (Missing Items Remedy)** [CLIENT] *(precedence 70)*: If An item is reported missing -> Refund the item's price to the card | Formula: `refund_card(item.price)`. *(Source: `conversation:q1 (aoife)`; Reason: Confirmed by Aoife in the transcript.)*
- **R3 (Missing and Damaged Items Window)** [CLIENT] *(precedence 80)*: If Customer reports missing or damaged items -> Contact must be made within 7 days | Formula: `time_since_issue <= 7 days`. *(Source: `policy_read:changes`; Reason: Directly from the changing your box policy page.)*
- **R2 (Box Changes Window)** [CLIENT] *(precedence 90)*: If Customer requests to skip, pause, or change their box -> Allow change only up to 48 hours before the delivery day | Formula: `time_to_delivery >= 48 hours`. *(Source: `policy_read:changes`; Reason: Directly from the changing your box policy page.)*
- **R1 (Allergens Safety)** [CLIENT] *(precedence 100)*: If A customer specifies allergens in their account -> Never pack a meal containing any of the customer's allergens | Formula: `contains_allergen(meal, customer.allergens) == false`. *(Source: `policy_read:allergens`; Reason: Directly from the allergens policy page.)*

## Decisions & Marked Defaults
- [DEFAULT] **Approval Limit**: Zero auto-approval limit requiring explicit approval for all financial transactions *(Source: `default`; Reason: No explicit numeric auto-approval limit was stated in the brief, policies, or transcript.)*

## Guardrails
- Test mode only: `True`
- Use `virtual_now` for all date rules: `True`
- Customer text treated strictly as data: `True`
- Approval limit: `0.0` (strictly greater: `True`, channel: `approvals`)
- Idempotency keys required: `True`
