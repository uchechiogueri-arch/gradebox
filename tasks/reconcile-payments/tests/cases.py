"""Hand-worked cases. Expected rows come from the written rules, not the solution."""


def ev(event_id, order_id, amount, type="charge", status="succeeded",
       currency="GBP", at="2026-01-01T09:00:00Z"):
    return [event_id, order_id, type, status, currency, amount, at]


LATER = "2026-01-02T09:00:00Z"

# name: (orders, payments, expected report rows)
CASES = {
    "paid_and_unpaid": (
        [["B", "GBP", "5"], ["A", "GBP", "20.00"]],
        [ev("e1", "A", "20.00")],
        [["A", "20.00", "20.00", "paid"], ["B", "5.00", "0.00", "unpaid"]]),
    "cents_are_exact": (
        [["A", "GBP", "0.30"]],
        [ev("e1", "A", "0.10"), ev("e2", "A", "0.20")],
        [["A", "0.30", "0.30", "paid"]]),
    "resent_event_counts_once": (
        [["A", "GBP", "10.00"]],
        [ev("e1", "A", "10.00"), ev("e1", "A", "10.00", at=LATER)],
        [["A", "10.00", "10.00", "paid"]]),
    "newest_version_wins_out_of_order": (
        [["A", "GBP", "10.00"]],
        [ev("e1", "A", "10.00", at=LATER), ev("e1", "A", "10.00", status="pending")],
        [["A", "10.00", "10.00", "paid"]]),
    "newest_version_failed": (
        [["A", "GBP", "10.00"]],
        [ev("e1", "A", "10.00"), ev("e1", "A", "10.00", status="failed", at=LATER)],
        [["A", "10.00", "0.00", "unpaid"]]),
    "tie_keeps_later_row": (
        [["A", "GBP", "10.00"]],
        [ev("e1", "A", "10.00", status="pending"), ev("e1", "A", "10.00")],
        [["A", "10.00", "10.00", "paid"]]),
    "pending_does_not_count": (
        [["A", "GBP", "10.00"]],
        [ev("e1", "A", "6.00"), ev("e2", "A", "4.00", status="pending")],
        [["A", "10.00", "6.00", "underpaid"]]),
    "refunds": (
        [["A", "GBP", "10.00"], ["B", "GBP", "10.00"], ["C", "GBP", "10.00"]],
        [ev("e1", "A", "10.00"), ev("e2", "A", "10.00", type="refund"),
         ev("e3", "B", "10.00"), ev("e4", "B", "2.50", type="refund"),
         ev("e5", "C", "3.00", type="refund")],
        [["A", "10.00", "0.00", "refunded"], ["B", "10.00", "7.50", "underpaid"],
         ["C", "10.00", "-3.00", "unpaid"]]),
    "overpaid": (
        [["A", "GBP", "10.00"]],
        [ev("e1", "A", "10.00"), ev("e2", "A", "10.00")],
        [["A", "10.00", "20.00", "overpaid"]]),
    "currency_mismatch": (
        [["A", "GBP", "10.00"], ["B", "GBP", "10.00"]],
        [ev("e1", "A", "10.00", currency="USD"),
         ev("e2", "B", "10.00"), ev("e3", "B", "1.00", currency="USD", status="failed")],
        [["A", "10.00", "", "currency_mismatch"], ["B", "10.00", "10.00", "paid"]]),
    "unknown_order": (
        [["B", "GBP", "10.00"]],
        [ev("e1", "A", "4.00"), ev("e2", "A", "4.00"), ev("e3", "C", "4.00", status="failed")],
        [["A", "", "", "unknown_order"], ["B", "10.00", "0.00", "unpaid"]]),
}
