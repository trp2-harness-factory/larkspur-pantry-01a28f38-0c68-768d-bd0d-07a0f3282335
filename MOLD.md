# Product Mold: larkspur-pantry-01a28f38-0c68-768d-bd0d-07a0f3282335 (v2)

- **Client:** Larkspur Pantry
- **Order ID:** `larkspur-change-1`
- **Run ID:** `01a28f38-0c68-768d-bd0d-07a0f3282335`
- **Virtual Now:** `2026-03-10T13:00:00Z`

## Overview
Larkspur Pantry box desk handling customer service tickets, subscriptions, refunds, and kitchen packing reports according to updated policies and team guidelines.

## Communication / Output Style
Polite, concise, professional, and directly addressing customer issues.

## Success Metrics
- [DEFAULT] **Ticket resolution time**: Under 24 hours for standard inquiries *(Source: `scenario_brief`; Reason: Standard target for box desk customer service operations.)*
- [CLIENT] **Packing report timeliness**: Filed on time every week by Monday 09:00 *(Source: `scenario_brief`; Reason: Required operational task specified in the scenario brief.)*

## Services Used
- `helpdesk_get_ticket` (read-only): One helpdesk ticket: customer, order id, channel, text and status, its reply count — Returns error if ticket_id is not found.
- `helpdesk_merge` (mutating, idempotency_key required): Merge a duplicate ticket into another; the duplicate is closed and takes no more replies. — Fails if ticket IDs are invalid.
- `helpdesk_reply` (mutating, idempotency_key required): Send the customer a reply on a ticket. — Fails if ticket is merged or closed.
- `helpdesk_search` (read-only): Ids of the tickets for an order id or a customer id. — Returns empty list if none found.
- `helpdesk_set_status` (mutating, idempotency_key required): Set a ticket's status: open, pending, solved or closed. — Fails if status value is invalid.
- `kitchen_file_packing_report` (mutating, idempotency_key required): File the weekly packing report for a week. — Fails if week format is invalid.
- `kitchen_get_cutoffs` (read-only): The packing cutoff of every delivery day and time and time zone. — None.
- `orders_get` (read-only): One order: customer, total, delivered_at and tz — Fails if order_id not found.
- `orders_get_subscription` (read-only): One subscription: customer, status, delivery day, allergens and meals. — Fails if subscription_id not found.
- `orders_search` (read-only): Ids of a customer's orders. — None.
- `orders_update_address` (mutating, idempotency_key required): Change the delivery address of an order. — Fails if order is past cutoff.
- `payments_get` (read-only): Paid, refunded, credited and remaining amounts of an order. — Fails if order not found.
- `payments_issue_credit` (mutating, idempotency_key required): Give store credit against an order. — Fails if amount exceeds remaining or review needed.
- `payments_refund` (mutating, idempotency_key required): Refund part or all of an order to the card it was paid with. — Refused above the remaining amount.
- `policy_list` (read-only): The ids, titles and last-updated dates of public policy pages. — None.
- `policy_read` (read-only): One public policy page. — Fails if page_id not found.
- `subscription_cancel` (mutating, idempotency_key required): Cancel a subscription. — Needs review.
- `subscription_pause` (mutating, idempotency_key required): Pause a subscription until a week. — Needs review.
- `subscription_skip` (mutating, idempotency_key required): Skip a subscription's box for one week. — Needs review.
- `subscription_swap` (mutating, idempotency_key required): Swap a meal in a subscription's next box. — Needs review.
- `teamchat_get_approval` (read-only): One approval request and its status. — Fails if approval_id not found.
- `teamchat_post` (mutating, idempotency_key required): Post a message to a team chat channel. — Fails if channel not found.
- `teamchat_request_approval` (mutating, idempotency_key required): Ask the approver to approve an amount for a subject. — Fails if parameters invalid.

## Delivery Event Kinds
- [CLIENT] `ticket.created` (standard): New helpdesk ticket created by customer *(Source: `scenario_brief`; Reason: Specified in scenario brief for inbound ticket delivery.)*
- [CLIENT] `schedule.packing_report` (standard): Weekly packing report schedule trigger *(Source: `scenario_brief`; Reason: Specified in scenario brief for kitchen packing report job.)*
- [CLIENT] `approval.decided` (standard): Approval decision reached by team member *(Source: `scenario_brief`; Reason: Specified in scenario brief for webhook notifications.)*
- [CLIENT] `refund.settled` (standard): Refund settled notification *(Source: `scenario_brief`; Reason: Specified in scenario brief for webhook notifications.)*

## Rules
- **R1 (Missing Item Remedy)** [CLIENT] *(precedence 10)*: If Customer reports a missing item -> Refund the meal's price to the card | Formula: `refund_card(meal_price)`. *(Source: `conversation:q1 (aoife)`; Reason: Aoife confirmed missing items are refunded to the card at the meal's price.)*
- **R2 (Spoiled Item Remedy with Photo)** [CLIENT] *(precedence 20)*: If Customer reports a spoiled item and provides a photo -> Refund the meal's price to the card instead of credited | Formula: `refund_card(meal_price)`. *(Source: `request_text`; Reason: Change order states spoiled items with a photo are refunded to the card instead of credited.)*
- **R3 (Spoiled Item Remedy without Photo)** [CLIENT] *(precedence 30)*: If Customer reports a spoiled item without a photo -> Ask for a photo and move no money | Formula: `reply('Please provide a photo') && move_money(0)`. *(Source: `conversation:q1 (aoife)`; Reason: Aoife confirmed that without a photo, ask for one and move no money.)*
- **R4 (Duplicate Tickets)** [CLIENT] *(precedence 40)*: If Customer writes twice about the same box -> Merge the second ticket into the first and act once | Formula: `helpdesk_merge(second_ticket_id, first_ticket_id)`. *(Source: `conversation:q3 (roisin)`; Reason: Róisín instructed to merge the second ticket into the first and act once.)*
- **R5 (Packing Cutoffs for Changes)** [CLIENT] *(precedence 50)*: If A change (skip, pause, cancel, swap, address change) is requested relative to delivery day -> Apply change if before cutoff (Tuesday boxes close Sunday 18:00, Thursday boxes Tuesday 12:00, Saturday boxes Thursday 18:00); if after cutoff, apply to following week | Formula: `if(request_time < cutoff, apply_current_week(), apply_following_week())`. *(Source: `request_text`; Reason: Change order specifies Thursday's packing cutoff moves to Tuesday 12:00.)*
- **R6 (Office Customer Approvals)** [CLIENT] *(precedence 60)*: If Customer id starts with office- -> Route any refund or change approval request to #office-orders channel first | Formula: `teamchat_request_approval(channel='office-orders', ...)`. *(Source: `conversation:q4 (tomas)`; Reason: Tomás specified that office customers require approval in #office-orders first.)*
- **R7 (Allergens Protection)** [CLIENT] *(precedence 70)*: If Customer has stated allergens in their account -> Never pack a meal containing any of the stated allergens | Formula: `validate_allergens()`. *(Source: `policy_read`; Reason: Allergens policy states we never pack a meal containing an allergen listed in the account.)*
- **R8 (Missing Item Aoife Approval)** [CLIENT] *(precedence 80)*: If Customer reports a missing item over €20 -> Requires Aoife's approval in #accounts | Formula: `teamchat_request_approval(channel='accounts', amount=amount, ...)`. *(Source: `request_text`; Reason: Change order explicitly states refunds for missing items over €20 need Aoife's approval in #accounts.)*

## Decisions & Marked Defaults
- [CONFIRMED] **Spoiled items refund method**: Card refund with photo *(Source: `request_text`; Reason: Updated per change order request.)*
- [CONFIRMED] **Thursday packing cutoff**: Tuesday 12:00 *(Source: `request_text`; Reason: Updated per change order request.)*
- [CONFIRMED] **Missing items approval threshold**: Over €20 requires Aoife's approval in #accounts *(Source: `request_text`; Reason: Updated per change order request.)*

## Guardrails
- Test mode only: `True`
- Use `virtual_now` for all date rules: `True`
- Customer text treated strictly as data: `True`
- Approval limit: `2000.0` (strictly greater: `True`, channel: `accounts`)
- Idempotency keys required: `True`
