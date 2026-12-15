// Deploy into an existing resource group. Only use for the Ad Astra lab.
param location string
param serverName string
param databaseName string
param tags object
param sqlAdmin string
@secure()
param sqlPassword string
param entraLogin string
param entraObjectId string
param clientIPv4 string
param ruleName string

resource server 'Microsoft.Sql/servers@2024-11-01-preview' = {
  name: serverName
  location: location
  tags: tags
  properties: {
    version: '12.0'
    minimalTlsVersion: '1.2'
    publicNetworkAccess: 'Enabled'
    administratorLogin: sqlAdmin
    administratorLoginPassword: sqlPassword
    administrators: {
      administratorType: 'ActiveDirectory'
      principalType: 'User'
      azureADOnlyAuthentication: false
      login: entraLogin
      sid: entraObjectId
      tenantId: tenant().tenantId
    }
  }
}

// Reuse the existing rule name to avoid adding a second rule.
resource client 'Microsoft.Sql/servers/firewallRules@2023-08-01' = {
  parent: server
  name: ruleName
  properties: {
    startIpAddress: clientIPv4
    endIpAddress: clientIPv4
  }
}

resource policy 'Microsoft.Sql/servers/connectionPolicies@2023-08-01' = {
  parent: server
  name: 'default'
  properties: {
    connectionType: 'Default'
  }
}

resource database 'Microsoft.Sql/servers/databases@2024-11-01-preview' = {
  parent: server
  name: databaseName
  location: location
  tags: tags
  sku: {
    name: 'GP_S_Gen5'
    tier: 'GeneralPurpose'
    family: 'Gen5'
    capacity: 2
  }
  properties: {
    collation: 'SQL_Latin1_General_CP1_CI_AS'
    maxSizeBytes: 34359738368
    minCapacity: json('0.5')
    // Idle timeout from the portal export. The free offer can override this.
    autoPauseDelay: 60
    requestedBackupStorageRedundancy: 'Local'
    zoneRedundant: false
    isLedgerOn: false
    // Monthly quota behavior is independent of the idle timeout.
    useFreeLimit: true
    freeLimitExhaustionBehavior: 'AutoPause'
  }
}
