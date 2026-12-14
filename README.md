# Ad Astra Financial | Enterprise Data Lakehouse

An end-to-end financial data engineering project integrating Azure SQL
Database, Azure Blob Storage, and Databricks through a metadata-driven
data processing framework built on Medallion Architecture.

**Project Status:** In Development

## Business Background

Ad Astra Financial (AAF) is a fictional regional financial institution
headquartered in Topeka, Kansas, serving individual and commercial
customers throughout the Midwest.

The organization generates data across multiple operational systems,
including core banking applications, payment processing gateways,
and external credit reporting agencies.

As data volumes and reporting requirements grow, the organization
requires a centralized analytics platform capable of integrating
disparate data sources and delivering reliable business insights.

## Business Problem

The existing data environment presents several challenges:

- Disconnected operational data sources and inconsistent data formats.
- Manual data extraction and transformation processes.
- Limited visibility into customer activity and financial risk.
- Inefficient reconciliation between operational systems.
- Limited self-service analytics capabilities.
- Difficulty maintaining consistent business definitions across reports.

## Project Objectives

- Develop a reusable, metadata-driven data ingestion framework.
- Integrate relational and file-based data sources.
- Implement Bronze, Silver, and Gold data processing layers.
- Support incremental data loading and pipeline recovery.
- Implement data validation, auditing, and operational monitoring.
- Develop analytics-ready dimensional data models.
- Enable interactive dashboards and conversational analytics.
- Maintain reproducible infrastructure and version-controlled source code.

## Technology Stack

| Category | Technology |
|---|---|
| Cloud Infrastructure | Microsoft Azure |
| Relational Database | Azure SQL Database |
| Object Storage | Azure Blob Storage |
| Data Engineering Platform | Databricks |
| Distributed Processing | Apache Spark |
| Programming Languages | Python, PySpark, SQL |
| Storage Framework | Delta Lake |
| File Ingestion | Auto Loader |
| Database Connectivity | JDBC |
| Orchestration | Databricks Jobs |
| Data Governance | Unity Catalog |
| Business Intelligence | Databricks AI/BI Dashboards |
| Conversational Analytics | Databricks Genie |
| Infrastructure as Code | Azure Bicep |
| Version Control | Git and GitHub |
| Local Development | VS Code and Conda |

## Proposed Architecture

```mermaid
flowchart TD
    subgraph Sources["Source Systems"]
        A[Azure SQL Database]
        B[Azure Blob Storage]
    end

    subgraph Ingestion["Data Ingestion"]
        C[Spark JDBC]
        D[Auto Loader]
    end

    subgraph Lakehouse["Databricks Lakehouse"]
        E[Bronze - Raw Data]
        F[Silver - Validated Data]
        G[Gold - Business Data Models]
    end

    subgraph Control["Orchestration and Control"]
        H[Databricks Jobs]
        I[Metadata and Audit Database]
    end

    subgraph Consumption["Analytics"]
        J[AI/BI Dashboards]
        K[Databricks Genie]
    end

    A --> C --> E
    B --> D --> E
    E --> F --> G
    G --> J
    G --> K

    H <--> I
    H -.-> C
    H -.-> D
    H -.-> F
    H -.-> G
```

## Source Systems

The project models six banking datasets distributed across two
source platforms.

| Dataset | Source | Description |
|---|---|---|
| branches | Azure SQL | Branch locations and organizational information |
| customers | Azure SQL | Customer demographics and identification |
| accounts | Azure SQL | Account types, balances, and status |
| transactions | Azure SQL | Financial transaction history |
| credit_bureau_reports | Blob Storage | External credit assessments |
| payment_gateway_logs | Blob Storage | Payment processing activity |

The project is intended to use synthetic banking data exclusively.

## Medallion Architecture

### Bronze Layer

Preserves source data with minimal transformation to support
traceability, historical analysis, and reprocessing.

- Raw data ingestion
- Source metadata preservation
- Ingestion timestamps
- Batch identification

### Silver Layer

Produces validated and standardized datasets for downstream processing.

- Data type enforcement
- Duplicate detection and removal
- Null and invalid value handling
- Referential integrity validation
- Data standardization
- Incremental record processing

### Gold Layer

Provides business-oriented data models optimized for reporting
and analytical workloads.

- Customer analytics
- Branch performance
- Transaction trends
- Credit risk analysis
- Account balance analysis
- Payment processing performance

## Metadata-Driven Framework

The proposed framework separates pipeline configuration from
execution logic to support reusable ingestion and transformation
processes.

| Control Table | Purpose |
|---|---|
| tables | Dataset registration and processing configuration |
| table_parameters | Dataset-specific processing parameters |
| table_watermarks | Incremental processing state |
| pipeline_runs | Execution history, metrics, and error logging |

The framework is designed to simplify onboarding additional datasets
and reduce duplicated pipeline logic.

## Repository Structure

```text
adastra-financial-lakehouse/
├── architecture/
├── dashboards/
├── docs/
├── infrastructure/
│   └── azure/
├── notebooks/
│   ├── bronze/
│   ├── silver/
│   ├── gold/
│   └── utilities/
├── sample_data/
├── sql/
│   ├── source/
│   └── metadata/
├── tests/
├── workflows/
├── environment.yml
├── requirements.txt
├── .gitignore
└── README.md
```

Directories will be populated as implementation progresses.

## Local Development Setup

### Prerequisites

- Python 3.11
- Conda
- Git
- Visual Studio Code
- Azure subscription
- Databricks workspace

### Clone the Repository

```bash
git clone https://github.com/markasmithks/adastra-financial-lakehouse.git
cd adastra-financial-lakehouse
```

### Create the Development Environment

```bash
conda env create -f environment.yml
conda activate adastra
python -m pip install -r requirements.txt
```

Spark workloads are intended to execute within Databricks.
The local Python environment supports development, synthetic data
generation, database interaction, and testing.

## Implementation Roadmap

- [x] Initialize GitHub repository
- [x] Configure local Python development environment
- [x] Create Azure resource group
- [ ] Provision Azure SQL Database
- [ ] Provision Azure Blob Storage
- [ ] Develop infrastructure as code
- [ ] Create source database schemas
- [ ] Prepare synthetic banking datasets
- [ ] Implement metadata and audit tables
- [ ] Configure Databricks workspace integration
- [ ] Implement JDBC ingestion
- [ ] Implement Auto Loader ingestion
- [ ] Develop Bronze layer
- [ ] Develop Silver layer
- [ ] Develop Gold layer
- [ ] Implement workflow orchestration
- [ ] Implement operational notifications
- [ ] Develop analytical dashboards
- [ ] Configure Databricks Genie
- [ ] Implement automated validation tests
- [ ] Complete deployment documentation

## Planned Engineering Extensions

Additional engineering objectives beyond the initial implementation
include:

- Financial transaction reconciliation.
- Idempotent pipeline execution and recovery testing.
- Historical account balance snapshots.
- Configurable data quality rules.
- Rejected record quarantine and reprocessing.
- Query performance analysis and optimization.
- Infrastructure reproducibility.
- Automated pipeline testing.

## Security

All development will use synthetic data. Database credentials,
access tokens, storage account keys, and other sensitive configuration
values will be excluded from version control.

## Acknowledgements

The initial project architecture is based on the Finance Domain
End-to-End Data Engineering Project in Databricks by Narendra Kumar
of DataBeli.

This repository documents my implementation, design decisions,
and independent engineering extensions.

## Author

**Mark A. Smith, Ph.D.**

Data Analytics | Data Engineering | Cloud Data Platforms

[GitHub](https://github.com/markasmithks)
