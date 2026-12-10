@description('Azure region')
param location string = resourceGroup().location

@description('Short name prefix, letters and numbers only')
param prefix string = 'citaw'

@description('Environment name')
@allowed(['dev', 'prod'])
param environment string = 'dev'

@description('Create the storage account + layer1/layer2 containers. Default off.')
param enableStorage bool = false

@description('Create Data Factory. Default off.')
param enableDataFactory bool = false

@description('Create Key Vault. Default off.')
param enableKeyVault bool = false

@description('Create Databricks workspace. Default off.')
param enableDatabricks bool = false

@description('Create Synapse workspace. Default off.')
param enableSynapse bool = false

@description('On-prem SQL server hostname (metadata only; password stays in Key Vault)')
param sqlServer string = 'onprem-sql.ridgeway.local'

@description('On-prem database name')
param sqlDatabase string = 'AdventureWorksLT'

var name = '${prefix}${environment}'
var tags = {
  project: 'azure-cit-adventureworks'
  environment: environment
  playlist: 'chris-in-tech'
}

module storage 'modules/storage.bicep' = if (enableStorage) {
  name: 'storage'
  params: {
    location: location
    name: 'st${name}'
    tags: tags
  }
}

module keyVault 'modules/keyvault.bicep' = if (enableKeyVault) {
  name: 'keyvault'
  params: {
    location: location
    name: 'kv-${prefix}-${environment}'
    tags: tags
  }
}

module dataFactory 'modules/datafactory.bicep' = if (enableDataFactory) {
  name: 'datafactory'
  params: {
    location: location
    name: 'adf-${prefix}-${environment}'
    tags: tags
    sqlServer: sqlServer
    sqlDatabase: sqlDatabase
  }
}

module databricks 'modules/databricks.bicep' = if (enableDatabricks) {
  name: 'databricks'
  params: {
    location: location
    name: 'dbw-${prefix}-${environment}'
    tags: tags
  }
}

module synapse 'modules/synapse.bicep' = if (enableSynapse) {
  name: 'synapse'
  params: {
    location: location
    name: 'syn-${prefix}-${environment}'
    tags: tags
    storageAccountId: enableStorage ? storage.outputs.id : ''
  }
}

output storageAccountName string = enableStorage ? storage.outputs.name : ''
output dataFactoryName string = enableDataFactory ? dataFactory.outputs.name : ''
output keyVaultName string = enableKeyVault ? keyVault.outputs.name : ''
output databricksName string = enableDatabricks ? databricks.outputs.name : ''
output synapseName string = enableSynapse ? synapse.outputs.name : ''
