output "resource_group_name" {
  value       = try(azurerm_resource_group.cit[0].name, null)
  description = "Null when every enable_* flag is false."
}

output "storage_account_name" {
  value = try(azurerm_storage_account.lake[0].name, null)
}

output "layer1_container" {
  value = try(azurerm_storage_data_lake_gen2_filesystem.layer1[0].name, null)
}

output "layer2_container" {
  value = try(azurerm_storage_data_lake_gen2_filesystem.layer2[0].name, null)
}

output "data_factory_name" {
  value = try(azurerm_data_factory.cit[0].name, null)
}

output "key_vault_name" {
  value = try(azurerm_key_vault.cit[0].name, null)
}

output "databricks_workspace_url" {
  value     = try(azurerm_databricks_workspace.cit[0].workspace_url, null)
  sensitive = false
}

output "synapse_name" {
  value = try(azurerm_synapse_workspace.cit[0].name, null)
}

output "sql_server" {
  value       = var.sql_server
  description = "On-prem hostname recorded for ADF linked-service parameters."
}

output "sql_database" {
  value = var.sql_database
}
