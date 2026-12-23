# gradebox

A coding task with an automated grader that runs untrusted submissions in Docker
and marks them pass or fail.

The task is [reconcile-payments](tasks/reconcile-payments/instruction.md): match
orders to payment events, handling resent events, refunds, mixed currencies and
exact money amounts.

## Run it

Grade a submission (needs Docker and Bash):

    ./grade.sh path/to/reconcile.py

Exit code 0 means pass, 1 means fail, and anything else means the grader could not run.

Test the grader itself (needs only Python 3.10+):

    python scripts/validate.py

## How it works

- `grade.sh` builds the image and runs the submission with no network and with
  memory, CPU and process limits.
- `tests/grade.py` runs the submission on 11 hand-worked cases. In Docker it runs
  the submission as `nobody`, which cannot read the tests.
- `scripts/validate.py` checks that the reference solution passes, and that the
  starter file and nine versions with deliberate bugs all fail.

## Limits

The solution and tests are public in this repository, so this shows how a grader
works; it is not a private exam. Docker limits what a submission can do, but it is
not a complete security boundary for hostile code.
