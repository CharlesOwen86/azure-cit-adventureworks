param location string
param name string
param tags object = {}
param sqlServer string
param sqlDatabase string

resource factory 'Microsoft.DataFactory/factories@2018-06-01' = {
  name: name
  location: location
  tags: tags
  identity: { type: 'SystemAssigned' }
  properties: {
    globalParameters: {
      sqlServer: { type: 'String', value: sqlServer }
      sqlDatabase: { type: 'String', value: sqlDatabase }
    }
  }
}

resource selfHosted 'Microsoft.DataFactory/factories/integrationRuntimes@2018-06-01' = {
  parent: factory
  name: 'ir-onprem-sql'
  properties: {
    type: 'SelfHosted'
    description: 'SHIR for on-prem SQL Server (AdventureWorks LT).'
  }
}

output id string = factory.id
output name string = factory.name
output principalId string = factory.identity.principalId
