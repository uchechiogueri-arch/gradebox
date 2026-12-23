# Reconcile payments

Complete `reconcile.py` so that this command writes a reconciliation report:

    python reconcile.py orders.csv payments.csv report.csv

**orders.csv:** `order_id,currency,amount`, one row per order.

**payments.csv:** `event_id,order_id,type,status,currency,amount,created_at`.
`type` is `charge` or `refund`. `status` is `succeeded`, `failed` or `pending`.
`created_at` is UTC in the form `2026-01-31T09:00:00Z`.

Rules:

1. The payment provider resends events. Rows sharing an `event_id` are versions of
   one event: keep only the one with the latest `created_at`. On a tie, keep the
   row that appears later in the file.
2. After that, only `succeeded` events count.
3. `net` is charges minus refunds. Amounts must be exact to the cent.
4. Give each order the first status that applies:
   - `currency_mismatch`: a counted event uses a different currency from the order
   - `unpaid`: no counted charge
   - `refunded`: there is a counted refund and `net` is zero or less
   - `overpaid`: `net` is more than the order amount
   - `paid`: `net` equals the order amount
   - `underpaid`: `net` is less than the order amount
5. If a counted event names an order that is not in `orders.csv`, report that
   order once with status `unknown_order`.

**report.csv:** header `order_id,expected,net,status`, sorted by `order_id` as text.
Write amounts with two decimals. Leave `net` empty for `currency_mismatch` and
`unknown_order`, and leave `expected` empty for `unknown_order`.

Use only the Python standard library. Each run has 10 seconds.
