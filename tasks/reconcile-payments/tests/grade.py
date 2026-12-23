"""Grade one submission. Prints JSON. Exit codes: 0 pass, 1 fail, 2 grader error."""
import csv
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from cases import CASES

HEADER = ["order_id", "expected", "net", "status"]
ORDERS = ["order_id", "currency", "amount"]
PAYMENTS = ["event_id", "order_id", "type", "status", "currency", "amount", "created_at"]
TIMEOUT = 10


def write_csv(path, header, rows):
    with open(path, "w", newline="") as f:
        csv.writer(f).writerows([header, *rows])


def run_case(script, case):
    """Return None if the case passes, otherwise a short reason."""
    orders, payments, expected = case
    # In Docker the grader is root, so run untrusted code as "nobody".
    as_root = hasattr(os, "geteuid") and os.geteuid() == 0
    user = {"user": "nobody", "group": "nogroup", "extra_groups": []} if as_root else {}
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        if as_root:
            work.chmod(0o777)
        write_csv(work / "orders.csv", ORDERS, orders)
        write_csv(work / "payments.csv", PAYMENTS, payments)
        try:
            done = subprocess.run(
                [sys.executable, str(script), "orders.csv", "payments.csv", "report.csv"],
                cwd=work, capture_output=True, timeout=TIMEOUT, **user)
        except subprocess.TimeoutExpired:
            return "timed out"
        if done.returncode:
            return f"exited with code {done.returncode}"
        report = work / "report.csv"
        if report.is_symlink() or not report.is_file():
            return "no report written"
        try:
            with open(report, newline="", encoding="utf-8") as f:
                actual = list(csv.reader(f))
        except (csv.Error, UnicodeDecodeError):
            return "report is not valid CSV"
    return None if actual == [HEADER, *expected] else "wrong report"


def main(script):
    script = Path(script).resolve(strict=True)
    failures = {}
    for name, case in CASES.items():
        reason = run_case(script, case)
        if reason:
            failures[name] = reason
    print(json.dumps({"passed": not failures, "cases": len(CASES), "failures": failures}, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1]))
    except Exception as error:
        print(f"grader error: {error!r}", file=sys.stderr)
        sys.exit(2)
