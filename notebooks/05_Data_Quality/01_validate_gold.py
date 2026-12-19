# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # Ad Astra Financial | Silver and Gold reconciliation
# MAGIC Run after all Gold writes finish, with no overlapping ingestion. Read-only.
# MAGIC Assumes one gateway record per transaction and a nonempty financial dataset.
# MAGIC Each failure raises an exception after the checks so a job can detect it.
# MAGIC A pass checks consistency, not freshness or upstream source completeness.

# COMMAND ----------

# Controlled failure testing
dbutils.widgets.text("simulate_failure", "false")

simulate_failure = (
    dbutils.widgets.get("simulate_failure")
    .strip()
    .lower() == "true"
)

print("Simulate failure:", simulate_failure)

# COMMAND ----------

checks = []
def check(label, actual, expected):
    passed = actual is not None and expected is not None and actual == expected
    checks.append((label, passed))
    print(f"{'PASS' if passed else 'FAIL'} | {label} | actual={actual} expected={expected}")

def query(sql):
    return spark.sql(sql).first().asDict()

def money(column):
    return f"ROUND(SUM(CAST({column} AS DECIMAL(28, 4))), 2)"

def keys(table, key):
    row = query(f"SELECT COUNT(*) AS n, COUNT(DISTINCT {key}) AS unique_n FROM adastra.{table}")
    check(table + " populated", row["n"] > 0, True)
    check(table + " duplicate or null keys", row["n"] - row["unique_n"], 0)
    return row["n"]

def compare_keys(left, right, key):
    n = keys(left, key)
    check(right + " row count", keys(right, key), n)
    # Equal unique counts plus full coverage imply identical key sets.
    missing = query(f"""
        SELECT COUNT(*) AS n FROM adastra.{left} a
        LEFT JOIN adastra.{right} b ON a.{key} = b.{key}
        WHERE b.{key} IS NULL
    """)
    check(left + " keys missing from " + right, missing["n"], 0)
    return n

# COMMAND ----------

customers = compare_keys("silver.customers", "gold.customer_360", "customer_id")
compare_keys("silver.branches", "gold.branch_performance", "branch_code")
transactions = compare_keys("silver.transactions", "silver.payment_gateway_logs", "txn_id")

for table in ["branch_performance", "risk_customer_summary"]:
    check(table + " customers", query(f"SELECT SUM(total_customers) AS n FROM adastra.gold.{table}")["n"], customers)

for source, column, targets in [
    ("accounts", "balance", {"customer_360": "total_balance", "branch_performance": "total_deposits"}),
    ("transactions", "amount", {t: "total_transaction_amount" for t in
                                ["customer_360", "branch_performance", "daily_bank_kpi"]})
]:
    baseline = query(f"""SELECT {money(column)} AS amount_sum, COUNT(*) AS n,
                        COUNT({column}) AS present FROM adastra.silver.{source}""")
    check(source + " missing amounts", baseline["n"] - baseline["present"], 0)
    for table, metric in targets.items():
        row = query(f"SELECT {money(metric)} AS amount_sum FROM adastra.gold.{table}")
        check(table + " " + metric, row["amount_sum"], baseline["amount_sum"])
        if source == "transactions":
            count = query(f"SELECT SUM(total_transactions) AS n FROM adastra.gold.{table}")
            check(table + " transactions", count["n"], transactions)

# COMMAND ----------

# Compare each outcome by gateway so offsetting errors across gateways are visible.
silver_sql = """
SELECT gateway_name, COUNT(*) AS n,
       SUM(CASE WHEN gateway_status = 'SUCCESS' THEN 1 ELSE 0 END) AS ok_n,
       SUM(CASE WHEN gateway_status = 'FAILED' THEN 1 ELSE 0 END) AS failed_n,
       SUM(CASE WHEN gateway_status = 'PENDING' THEN 1 ELSE 0 END) AS pending_n
FROM adastra.silver.payment_gateway_logs GROUP BY gateway_name
"""
gold_sql = """
SELECT gateway_name, SUM(total_transactions) AS n,
       SUM(successful_transactions) AS ok_n, SUM(failed_transactions) AS failed_n,
       SUM(pending_transactions) AS pending_n
FROM adastra.gold.transaction_channel_summary GROUP BY gateway_name
"""
def gateways(sql):
    return {r["gateway_name"]: r.asDict() for r in spark.sql(sql).collect()}

silver, gold = gateways(silver_sql), gateways(gold_sql)
check("missing gateway names", None in silver, False)
check("gateway names match", set(gold) == set(silver), True)
for name, row in silver.items():
    check(f"{name} unclassified outcomes", row["n"] - row["ok_n"] - row["failed_n"] - row["pending_n"], 0)
    for metric in ["n", "ok_n", "failed_n", "pending_n"]:
        check(f"{name} {metric}", gold.get(name, {}).get(metric), row[metric])

bad = query("""
SELECT COUNT(*) AS n FROM adastra.gold.transaction_channel_summary
WHERE total_transactions IS NULL OR successful_transactions IS NULL
   OR failed_transactions IS NULL OR pending_transactions IS NULL
   OR total_transactions <> successful_transactions + failed_transactions + pending_transactions
""")
check("unreconciled channel summary rows", bad["n"], 0)

# Controlled data quality failure test
if simulate_failure:
    check(
        "CONTROLLED TEST - Simulated reconciliation failure",
        1,
        0
    )

failed = [label for label, passed in checks if not passed]
print(f"{len(checks)-len(failed)}/{len(checks)} checks passed")
if failed:
    raise RuntimeError("Ad Astra validation failed: " + ", ".join(failed))

# Publish validation results to downstream tasks
dbutils.jobs.taskValues.set(
    key="total_checks",
    value=len(checks)
)

dbutils.jobs.taskValues.set(
    key="passed_checks",
    value=len(checks) - len(failed)
)

dbutils.jobs.taskValues.set(
    key="failed_checks",
    value=len(failed)
)
