FROM python:3.12-slim
COPY tasks/reconcile-payments/tests/ /tests/
# Only root can read the tests; submissions run as "nobody".
RUN chmod -R go-rwx /tests
ENV PYTHONDONTWRITEBYTECODE=1
ENTRYPOINT ["python", "/tests/grade.py", "/submission/reconcile.py"]
