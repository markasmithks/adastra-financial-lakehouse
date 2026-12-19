# Ad Astra Financial Lakehouse

A successful job once produced **14,562 customer rows for 5,000 customers**. A full refresh had appended branch records, so joining customers to branches multiplied rows. I corrected the load behavior and added automated checks for unique keys, coverage and financial totals. The master job now sends its success email only after validation passes.

This project models five Kansas branches with synthetic banking data. It combines Azure SQL and CSV feeds in Databricks using PySpark, Delta Lake, Unity Catalog and SQL. Four dashboard pages cover executive metrics, customer segments, branch performance and payment channels.

![Executive dashboard showing 5K customers, $13.94M deposits, 20K transactions, 1.5K high-risk customers and an average score of 590.86](docs/adastra/executive.webp)

[Data dictionary](docs/adastra/data.md) · [Setup and recovery](docs/adastra/runbook.md) · [Workflow configuration](infrastructure/databricks/README.md)

## What the numbers represent

| Reconciliation | Observed result |
| --- | ---: |
| Customer 360 rows and distinct customer IDs | 5,000 each |
| Account balances across 5,500 accounts, Customer 360 and branch totals | $13,935,391.07 |
| Transaction amount across Silver, Customer 360, branches and daily KPIs | $10,034,523.10 |
| Gateway outcomes | 18,041 successful + 1,580 failed + 379 pending = 20,000 |
| Automated validation with four gateways | 53 of 53 passed |

These figures describe the sample after the incremental batch. The validation notebook compares current datasets, so the totals can change when new records arrive.

## Architecture

![Azure SQL and CSV feeds flow through Bronze, Silver and Gold to Databricks dashboards](docs/adastra/architecture.svg)

Metadata controls table selection, load strategy, merge keys and watermarks. The master job passes its run ID to child jobs so audit records for all six Silver and five Gold tables can be reported together.

## Execution and recovery

```mermaid
flowchart TD
    A[CSV to Silver] --> C[Silver to Gold]
    B[Azure SQL to Silver] --> C
    C --> D[Validate Gold]
    D -->|Passed| E[HTML execution report]
    D -->|Failed in controlled test| F[Job failure alert]
```

I deliberately failed one extra check. Validation ran twice and the email task recorded **Upstream failed** with zero execution time. Databricks delivered a failure alert. A repair with simulation disabled returned 53 passing checks and a success report under the original run ID.

![Controlled failure with successful upstream tasks, failed validation and skipped email](docs/adastra/failure.webp)

Validation gates the email. Gold writes finish before validation, so dashboards can still read newly written tables if a check fails.

## Engineering decisions

- **Repeatable refreshes.** Overwrite the full branch snapshot in Bronze. An unchanged rerun processed five branches and zero incremental rows on the other feeds. The Gold row counts remained stable.
- **Credit history.** Match reports by customer and pull date. Use a shared latest-report view for current risk metrics. A separate [merge test](docs/adastra/merge.webp) preserved January, corrected February and inserted March.
- **Payment outcomes.** A two-category chart omitted 379 pending transactions. Adding pending counts to Gold brought the [unclassified total to zero](docs/adastra/outcomes.webp). Validation now compares each gateway with Silver.
- **Operations.** Queue overlapping master runs. Keep ingestion parallel within a run. Pass validation counts to the email task and use a separate job failure alert.

## Code guide

| Location | Purpose |
| --- | --- |
| `sql/source/` | Source schema, history and incremental SQL |
| `infrastructure/azure/` | Bicep and infrastructure preview |
| `infrastructure/databricks/` | Four parameterized job definitions |
| `notebooks/01_Setup_Metadata/` | Configuration and diagnostic queries |
| `notebooks/02_Source_to_Silver/` | Metadata lookup, ingestion and merge logic |
| `notebooks/03_Silver_to_Gold/` | Gold driver and reporting transformations |
| `notebooks/04_Email_Notification/` | HTML report and delivery |
| `notebooks/05_Data_Quality/` | Silver-to-Gold validation and controlled failure switch |

## Project origin

Adapted from [DataBeli’s banking project](https://www.youtube.com/watch?v=aEGan35iBbE). My extensions include Kansas and USD localization, corrections to join and load behavior, composite keys, automated reconciliation, controlled failure testing and parameterized job definitions.
