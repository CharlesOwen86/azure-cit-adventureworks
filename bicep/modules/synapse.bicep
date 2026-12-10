param location string
param name string
param tags object = {}
param storageAccountId string = ''

resource workspace 'Microsoft.Synapse/workspaces@2021-06-01' = {
  name: name
  location: location
  tags: tags
  identity: { type: 'SystemAssigned' }
  properties: {
    defaultDataLakeStorage: storageAccountId == '' ? null : {
      accountUrl: 'https://${last(split(storageAccountId, '/'))}.dfs.core.windows.net'
      filesystem: 'layer2'
    }
    sqlAdministratorLogin: 'synadmin'
    managedVirtualNetwork: 'default'
  }
}

output id string = workspace.id
output name string = workspace.name
output connectivityEndpoints object = workspace.properties.connectivityEndpoints
