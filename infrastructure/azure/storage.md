# Storage preview

From the repo root, sign in with Azure CLI and confirm the subscription. Use the public IPv4 from the portal rule for comparison. Leave private exports outside Git.

```powershell
az account show --query name -o tsv
$clientIP = Read-Host 'Client public IPv4'
az deployment group what-if --subscription mas-sub-1 --resource-group rg-adastra-dev --template-file .\infrastructure\azure\storage.dev.bicep --parameters "clientIPv4=$clientIP"
```

The development entry point passes names, tags and IP into modules/storage.bicep. The module sets the account, blob service and file service properties. It preserves the trusted-services exception and declares exactly one IPv4 rule. A real deployment could replace other IP rules. Check differences before applying anything. No containers, role assignments or SQL changes are defined. Keep preview output private.

## Infrastructure Validation

The Bicep implementation was validated against the existing
Azure deployment using Azure Resource Manager what-if analysis.

### Validation Results

| Resource | Result |
|---|---|
| Storage Account | No change |
| Blob Service | No change |
| File Service | Known property discrepancy |

### Known Differences

Azure reports the following SMB configuration property:

- protocolSettings.smb.directoryLease.enabled = false

Explicitly declaring this property produces Bicep compiler
warning BCP037 with Bicep CLI version 0.49.2.

The property has been intentionally omitted pending confirmation
of API and compiler support. Azure Files is outside the current
project scope.

No infrastructure changes were applied during validation.