# Setup, verification and recovery

## Before the first run

Use a dedicated development environment with synthetic data. The following procedure assumes access to Azure SQL, a Databricks workspace with Unity Catalog, notebook compute, a SQL warehouse and an authorized mail account. Cloud compute can incur charges.

1. Review the Azure Bicep parameters, network rules, subscription and preview script in `infrastructure/azure`. The original preview uses environment-specific settings. Replace them before use. Provision or select a development database named `adastra_db` and restrict access to required clients.
2. Review and execute `sql/source/01_create_tables.sql` and then `02_insert_historical_data.sql` from the same directory against the development database. Reserve `03_incremental_data.sql` for the second batch.
3. Make the repository notebooks available in the workspace. Configure the JDBC connection and mail credentials using the secret scopes and keys referenced in the ingestion and email notebooks. Check sender and recipient addresses separately from job alert settings. Keep credentials and private parameter files out of Git.
4. Review `01_setup_metadata` in a clean environment. Ensure the catalog, schemas, source volume, metadata tables and initial configuration exist. Verify table 5 uses MERGE with the key string `customer_id,bureau_pull_date`. Avoid replaying seed inserts in a populated workspace.
5. Place initial CSVs in the respective `credit_bureau_reports/` and `payment_gateway_logs/` directories below `/Volumes/adastra/source/volume/`. Obtain the matching synthetic source files separately if absent. Preserve the Auto Loader checkpoints between runs.
6. Configure the four jobs using the [bundle notes](../../infrastructure/databricks/README.md). Verify workspace paths, permissions, secrets and failure recipients. The original workspace jobs were tested. The exported bundle has only been checked locally. Bind existing jobs before adopting them into a deployment.
7. On a fresh installation, build Silver first using the ingestion jobs with a shared, unique run ID and the two source systems `blob` and `sqlserver`. Once Silver exists, create the latest credit report view using the specific view definition in `02_check_metadata`. Confirm it resolves before running Gold. Do not execute the entire diagnostic notebook because it may contain maintenance statements.

## Verify the incremental batch

Run the master workflow with simulation disabled. After the historical baseline, apply the incremental SQL once and add the incremental CSVs once. Skip any batch already applied. The original demonstration loaded both CSV files per feed together. Separating them is a follow-up test of incremental file ingestion.

Check that all three source and transformation tasks succeed before validation. Confirm the HTML report uses the same run ID and shows no failed tables. Rerun without source changes and compare counts and amounts with the prior run. The following read-only queries use the post-incremental sample.

```sql
SELECT COUNT(*) AS accounts, ROUND(SUM(balance), 2) AS deposits
FROM adastra.silver.accounts;

SELECT COUNT(*) AS customers, COUNT(DISTINCT customer_id) AS unique_customers,
       ROUND(SUM(total_balance), 2) AS deposits
FROM adastra.gold.customer_360;

SELECT SUM(total_transactions) AS transactions,
       SUM(pending_transactions) AS pending,
       SUM(total_transactions - successful_transactions
           - failed_transactions - pending_transactions) AS unclassified
FROM adastra.gold.transaction_channel_summary;

SELECT customer_id, bureau_pull_date, COUNT(*) AS reports
FROM adastra.silver.credit_bureau_reports
GROUP BY customer_id, bureau_pull_date
HAVING COUNT(*) > 1 OR customer_id IS NULL OR bureau_pull_date IS NULL;
```

Expected results are 5,500 accounts, 5,000 distinct customers, $13,935,391.07 in both balance queries, 20,000 transactions, 379 pending and zero unclassified. The final query should return no rows.

## Controlled failure drill

Use an isolated development run with authorized alert recipients. The normal upstream tasks still write tables and consume compute.

1. Override `simulate_failure` to `true` for one master execution. Preserve the run ID expression.
2. Confirm that validation fails specifically on the simulated reconciliation check. Check that the email task shows upstream failure and a native job alert arrives.
3. Repair that run with `simulate_failure=false`. Select only validation and email when the upstream tables remain valid. For a real data error, correct the cause and rerun affected transformations first.
4. Verify the original run ID, passing checks and successful email. The demonstrated repair passed 53 checks. The count varies with the number of gateways.

## Known boundaries

- The strict pull-date watermark skips late reports and corrections dated on or before the last watermark. The isolated merge test bypassed that filter. A reliable arrival timestamp or a deduplicated replay window would address this separately.
- The composite key assumes one report per customer per date. Multiple reports on one day require a more specific identifier.
- Matching totals cannot detect missing upstream data shared by both layers. Check freshness and expected audit coverage separately.
- The native failure email displayed Untitled even though the exported master has a name. Correlate notifications by run ID.
