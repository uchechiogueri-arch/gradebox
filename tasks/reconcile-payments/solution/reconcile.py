"""Reference solution for reconcile-payments."""
import csv
import sys
from collections import defaultdict
from decimal import Decimal


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def latest_events(rows):
    """Keep the newest version of each event; later rows win ties."""
    latest = {}
    for row in rows:
        seen = latest.get(row["event_id"])
        if seen is None or row["created_at"] >= seen["created_at"]:
            latest[row["event_id"]] = row
    return latest.values()


def classify(order, events):
    """Return (net, status) for one order and its counted events."""
    if any(e["currency"] != order["currency"] for e in events):
        return None, "currency_mismatch"
    charges = [Decimal(e["amount"]) for e in events if e["type"] == "charge"]
    refunds = [Decimal(e["amount"]) for e in events if e["type"] == "refund"]
    net = sum(charges, Decimal(0)) - sum(refunds, Decimal(0))
    expected = Decimal(order["amount"])
    if not charges:
        return net, "unpaid"
    if refunds and net <= 0:
        return net, "refunded"
    if net > expected:
        return net, "overpaid"
    if net == expected:
        return net, "paid"
    return net, "underpaid"


def main(orders_path, payments_path, report_path):
    orders = {o["order_id"]: o for o in read(orders_path)}
    events = defaultdict(list)
    for event in latest_events(read(payments_path)):
        if event["status"] == "succeeded":
            events[event["order_id"]].append(event)

    report = []
    for order_id in sorted(orders.keys() | events.keys()):
        if order_id not in orders:
            report.append([order_id, "", "", "unknown_order"])
            continue
        order = orders[order_id]
        net, status = classify(order, events.get(order_id, []))
        net_text = "" if net is None else f"{net:.2f}"
        report.append([order_id, f"{Decimal(order['amount']):.2f}", net_text, status])

    with open(report_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["order_id", "expected", "net", "status"])
        writer.writerows(report)


if __name__ == "__main__":
    main(*sys.argv[1:4])
