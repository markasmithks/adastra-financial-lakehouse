# Data dictionary

All tables below are in the `adastra` catalog. Counts describe the demonstrated post-incremental dataset.

## Silver

| Table | One row represents | Rows | Key or rule |
| --- | --- | ---: | --- |
| customers | Customer | 5,000 | customer_id, linked to branch_code |
| branches | Branch | 5 | branch_code, full snapshot |
| accounts | Account | 5,500 | account_id, balance included in deposit totals |
| transactions | Transaction | 20,000 | txn_id, amount and txn_timestamp |
| payment_gateway_logs | Gateway outcome | 20,000 | One record per txn_id in this sample |
| credit_bureau_reports | Credit report | 5,500 | customer_id and bureau_pull_date |

The view `silver.latest_credit_bureau_reports` selects the newest report per customer. It keeps 5,000 current records for risk calculations while preserving the underlying history. The sample contains 1,498 high-risk customers and has an average credit score of 590.86.

## Gold

| Table | Grain | Rows | Interpretation |
| --- | --- | ---: | --- |
| customer_360 | Customer | 5,000 | Customer balances, activity, segment and current credit metrics |
| branch_performance | Branch | 5 | Customer counts, deposits and transaction activity |
| transaction_channel_summary | Date, gateway and device | 6,148 | Sum total_transactions to count transactions |
| daily_bank_kpi | Transaction date | 423 | Daily activity plus repeated current bank metrics |
| risk_customer_summary | Risk grade | 3 | Current customer counts, external loans and overdue amounts |

## Dashboard rules

- Deposits equal the sum of account balances in this model. Transaction amounts measure activity and cannot be added to deposits.
- For time trends, use daily transaction count and amount. Do not sum repeated balances or high-risk counts across dates. The credit snapshot does not reconstruct historical risk.
- For gateway success rates, divide summed successes by summed transactions, including pending outcomes. For the sample, 18,041 / 20,000 = 90.205%. Avoid averaging percentages across gateways.
- A segment dataset already grouped by segment contains one row per category. Sum the customer counts to size bars or slices.
- Average processing times require weights when combining groups. Use the underlying logs if counts of non-null processing times are unavailable.

## Metadata

`metadata.tables` identifies datasets. `table_parameters` supplies load type, keys and watermark column. `table_watermarks` stores incremental boundaries. `pipeline_runs` records table execution results by run ID. A zero ingestion count means no rows processed in that run. Gold counts reflect output rows at the grain above.
