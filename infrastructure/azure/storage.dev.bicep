// Independent entry point so storage previews never require SQL credentials.
param clientIPv4 string
param accountName string = 'stadastramasdev'
param location string = 'centralus'

module storage './modules/storage.bicep' = {
  name: 'adastra-storage-dev'
  params: {
    accountName: accountName
    location: location
    clientIPv4: clientIPv4
    tags: {
      Project: 'AdAstraFinancial'
      Environment: 'Development'
      Owner: 'MarkSmith'
      Purpose: 'DataEngineerPortfolio'
    }
  }
}
