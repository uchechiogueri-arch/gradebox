"""Starter file: writes an empty report. Replace main() with your solution."""
import csv
import sys


def main(orders_path, payments_path, report_path):
    with open(report_path, "w", newline="") as f:
        csv.writer(f).writerow(["order_id", "expected", "net", "status"])


if __name__ == "__main__":
    main(*sys.argv[1:4])
