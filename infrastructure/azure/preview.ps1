# Run in PowerShell with Azure CLI signed in. Reads an extracted, private parameters.json.
param([Parameter(Mandatory)][string]$ParametersFile)
$ErrorActionPreference = 'Stop'
$p = (Get-Content -LiteralPath $ParametersFile -Raw | ConvertFrom-Json).parameters
$account = az account show --output json | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or $account.name -ne 'mas-sub-1' -or
    $account.tenantId -ne $p.administrators.value.tenantId -or
    $p.maintenanceConfigurationId.value -notlike "/subscriptions/$($account.id)/*") {
  throw 'Check the active subscription and tenant against the export.'
}
if ($p.serverName.value -ne 'sql-adastra-mas-dev' -or $p.databaseName.value -ne 'adastra_db' -or
    $p.clientIpValue.value -eq '0.0.0.0' -or !$p.clientIpValue.value) {
  throw 'Unexpected database or client address.'
}
$rg = 'rg-adastra-dev'
az sql db show -g $rg -s $p.serverName.value -n $p.databaseName.value --query '{status:status,sku:sku.name,free:useFreeLimit,limit:freeLimitExhaustionBehavior,idleMinutes:autoPauseDelay}' -o json
if ($LASTEXITCODE -ne 0) { throw 'Live database lookup failed.' }
$tags = @{Project='AdAstraFinancial';Environment='Development';Purpose='DataEngineerPortfolio';Owner=$p.serverTags.value.Owner}
$values = @{
  location=$p.location.value
  serverName=$p.serverName.value
  databaseName=$p.databaseName.value
  tags=$tags
  sqlAdmin=$p.administratorLogin.value
  entraLogin=$p.administrators.value.login
  entraObjectId=$p.administrators.value.sid
  clientIPv4=$p.clientIpValue.value
  ruleName='ClientIp-2026-12-14_17-14-16'
}
# Exclude the password. Azure CLI prompts for the secure parameter interactively.
$tmp = [IO.Path]::GetTempFileName()
try {
  $wrapped = @{}
  foreach ($key in $values.Keys) { $wrapped[$key] = @{value=$values[$key]} }
  [IO.File]::WriteAllText($tmp, (@{'$schema'='https://schema.management.azure.com/schemas/2019-04-01/deploymentParameters.json#';contentVersion='1.0.0.0';parameters=$wrapped} | ConvertTo-Json -Depth 8))
  az deployment group what-if --resource-group $rg --template-file (Join-Path $PSScriptRoot 'main.bicep') --parameters "@$tmp"
  if ($LASTEXITCODE -ne 0) { throw 'Preview failed.' }
} finally {
  Remove-Item -LiteralPath $tmp -Force
}
