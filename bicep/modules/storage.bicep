param location string
param name string
param tags object = {}

resource account 'Microsoft.Storage/storageAccounts@2023-01-01' = {
  name: name
  location: location
  tags: tags
  sku: { name: 'Standard_LRS' }
  kind: 'StorageV2'
  properties: {
    isHnsEnabled: true
    minimumTlsVersion: 'TLS1_2'
    allowBlobPublicAccess: false
    supportsHttpsTrafficOnly: true
  }
}

resource layer1 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-01-01' = {
  name: '${account.name}/default/layer1'
  properties: { publicAccess: 'None' }
}

resource layer2 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-01-01' = {
  name: '${account.name}/default/layer2'
  properties: { publicAccess: 'None' }
}

output id string = account.id
output name string = account.name
output dfsEndpoint string = account.properties.primaryEndpoints.dfs
