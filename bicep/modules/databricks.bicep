param location string
param name string
param tags object = {}

resource workspace 'Microsoft.Databricks/workspaces@2024-05-01' = {
  name: name
  location: location
  tags: tags
  sku: { name: 'standard' }
  properties: {
    managedResourceGroupId: '${subscription().id}/resourceGroups/rg-${name}-managed'
    parameters: {
      enableNoPublicIp: { value: true }
    }
  }
}

output id string = workspace.id
output name string = workspace.name
output workspaceUrl string = workspace.properties.workspaceUrl
