# Ad Astra SQL development infrastructure

The portal export describes a requested configuration. Check the deployed state separately.
Keep template.zip and its extracted files outside the repository.

## Preview from the repository root

Install Azure CLI with Bicep support and use interactive PowerShell. Extract the original ZIP into Downloads/template first.

```powershell
az login
az account set --subscription mas-sub-1
az bicep build --file .\infrastructure\azure\main.bicep --stdout | Out-Null
.\infrastructure\azure\preview.ps1 -ParametersFile "$HOME\Downloads\template\parameters.json"
```

The helper checks the subscription and tenant, reads the live database summary and requests a resource group what-if. It uses a temporary parameters file containing personal identifiers and removes it on exit. Enter the existing SQL password only at the secure CLI prompt. Keep the output private. No deployment command is included.

## Review before any future deployment

- The server is managed by this template. Supplying a different password during deployment can reset it. The tenant comes from the deployment context.
- The firewall rule reuses the exported rule name and IP. Verify the IP is still yours. No broad Azure rule is created. Existing extra rules are not removed by incremental deployment.
- Expect the Project tag key to lose a trailing space on both resources. Owner comes from the private export.
- Check GP_S_Gen5_2, 32 GiB, Local backups, useFreeLimit true and AutoPause. The exported 60-minute idle timer is separate from monthly exhaustion. Check the live timer before adopting any difference.
- Investigate unexpected creates, deletes, identity changes or paid settings. What-if can report differences for write-only secrets.
- The template omits inactive portal branches and relies on default maintenance and service-managed encryption. It creates no tables or data. The helper targets this particular export. For a fresh environment supply all main.bicep parameters separately, including the current authorized client IP and a globally available server name.
