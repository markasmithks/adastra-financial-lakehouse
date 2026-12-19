# Ad Astra Financial | Databricks workflows

Four job definitions from workspace exports. The bundle root is infrastructure/databricks. The dev target requires an existing workspace and three configuration values.

## Scope

This bundle describes jobs that use existing workspace notebooks. It does not provision notebooks, catalogs, data, secret scopes or Azure resources. The alert_email variable only controls native job failure alerts. Review sender and recipient settings in the custom email notebook separately.

The master starts two ingestion tasks, waits for both, runs Gold, validates results and sends a report. Both ingestion tasks reference the same job. The Silver loop invokes the inner job for each table. The Gold loop invokes the driver notebook. Both loops allow four concurrent iterations. Master queueing is enabled with one concurrent run.

## Validate from PowerShell

Use an authenticated Databricks CLI profile for the intended workspace. From infrastructure/databricks run the following commands. Supply actual workspace paths when prompted. The notebook root ends in /notebooks without a trailing slash.

```powershell
$env:BUNDLE_VAR_notebook_root = Read-Host "Workspace notebook root"
$env:BUNDLE_VAR_job_folder = Read-Host "Workspace folder for jobs"
$env:BUNDLE_VAR_alert_email = Read-Host "Failure notification email"
databricks bundle validate -t dev
```

Review warnings. No deployment is needed for repository review. Deploying without binding existing jobs can create duplicate jobs. Review existing resource bindings before any deployment.

## Operational checks

The successful run reported 11 audit entries and 53 passed checks across four gateways. The controlled test used simulate_failure=true for one run. Validation failed, the success email was skipped and the native alert arrived. Repair with simulate_failure=false restored the success report under the original run ID. Keep failure simulation off for routine runs.

The notification displayed Untitled despite a named master in the export. The reason remains unverified. The source job retains the exported standalone run_id default of 12345. Use the master for normal runs so it passes its own run ID.

## Workflow dependencies

```mermaid
flowchart TD
  A[CSV ingestion] --> C[Silver to Gold]
  B[Azure SQL ingestion] --> C
  C --> D[Validate Gold]
  D --> E[Send success report]
```

| Job | Maximum runs | Responsibility |
| --- | ---: | --- |
| Adastra Financial Master Pipeline | 1 | Launch both sources, transform, validate and notify |
| adastra_source_to_silver | 5 | Read source metadata and dispatch tables |
| adastra_source_to_silver_inner | 4 | Read table parameters, ingest Bronze and write Silver |
| adastra_silver_to_gold | 5 | Read Silver metadata and run the Gold driver |

The Gold job retains its exported standalone run_id default of 123456. Both placeholder run IDs are for compatibility. Supply a unique run ID for any standalone invocation to avoid confusing audit history.

## Verification boundary

Local checks covered YAML parsing, job links, dependencies and task value references. Run CLI validation against the intended workspace before deployment. The operational results above are from the existing workspace jobs. The parameterized bundle has not been deployed.
