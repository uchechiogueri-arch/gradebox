"""Test the grader itself: the solution must pass; the starter and known bugs must fail."""
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TASK = Path(__file__).resolve().parent.parent / "tasks" / "reconcile-payments"

# name: (correct code, buggy replacement)
BUGS = {
    "float_money": ("Decimal(", "float("),
    "duplicates_counted": ("latest[row[\"event_id\"]] = row", "latest[len(latest)] = row"),
    "first_version_wins": ("row[\"created_at\"] >= seen[\"created_at\"]", "False"),
    "last_row_wins": ("row[\"created_at\"] >= seen[\"created_at\"]", "True"),
    "tie_keeps_first": (">= seen", "> seen"),
    "pending_counted": ("== \"succeeded\"", "!= \"failed\""),
    "currency_ignored": ("e[\"currency\"] != order[\"currency\"]", "False"),
    "refunds_ignored": (" - sum(refunds, Decimal(0))", ""),
    "unknown_orders_dropped": ("orders.keys() | events.keys()", "orders.keys()"),
}


def grade(script):
    done = subprocess.run([sys.executable, str(TASK / "tests" / "grade.py"), str(script)],
                          capture_output=True, text=True)
    return done.returncode, done.stderr


def main():
    solution = TASK / "solution" / "reconcile.py"
    source = solution.read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        checks = [("solution", solution, 0), ("starter", TASK / "starter" / "reconcile.py", 1)]
        for name, (good, bad) in BUGS.items():
            if good not in source:
                sys.exit(f"{name}: the code to replace is no longer in the solution")
            path = Path(tmp) / f"{name}.py"
            path.write_text(source.replace(good, bad), encoding="utf-8")
            checks.append((name, path, 1))
        with ThreadPoolExecutor(4) as pool:
            results = list(pool.map(lambda c: grade(c[1]), checks))
    ok = True
    for (name, _, wanted), (code, stderr) in zip(checks, results):
        good = code == wanted
        ok &= good
        print(f"{'ok ' if good else 'BAD'} {name}: exit {code}, wanted {wanted} {stderr.strip()}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
