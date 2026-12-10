locals {
  name_prefix = "${var.project_name}${var.environment}"
  common_tags = merge(
    {
      Project     = var.project_name
      Environment = var.environment
      ManagedBy   = "terraform"
      Playlist    = "chris-in-tech-azure"
    },
    var.tags
  )
}

resource "azurerm_resource_group" "cit" {
  count    = var.enable_storage || var.enable_key_vault || var.enable_data_factory || var.enable_databricks || var.enable_synapse ? 1 : 0
  name     = "rg-${var.project_name}-${var.environment}"
  location = var.location
  tags     = local.common_tags
}

resource "azurerm_storage_account" "lake" {
  count                    = var.enable_storage ? 1 : 0
  name                     = "st${local.name_prefix}"
  resource_group_name      = azurerm_resource_group.cit[0].name
  location                 = azurerm_resource_group.cit[0].location
  account_tier             = "Standard"
  account_replication_type = "LRS"
  account_kind             = "StorageV2"
  is_hns_enabled           = true
  min_tls_version          = "TLS1_2"
  tags                     = local.common_tags
}

resource "azurerm_storage_data_lake_gen2_filesystem" "layer1" {
  count              = var.enable_storage ? 1 : 0
  name               = "layer1"
  storage_account_id = azurerm_storage_account.lake[0].id
}

resource "azurerm_storage_data_lake_gen2_filesystem" "layer2" {
  count              = var.enable_storage ? 1 : 0
  name               = "layer2"
  storage_account_id = azurerm_storage_account.lake[0].id
}

resource "azurerm_key_vault" "cit" {
  count                      = var.enable_key_vault ? 1 : 0
  name                       = "kv-${var.project_name}-${var.environment}"
  location                   = azurerm_resource_group.cit[0].location
  resource_group_name        = azurerm_resource_group.cit[0].name
  tenant_id                  = data.azurerm_client_config.current[0].tenant_id
  sku_name                   = "standard"
  enable_rbac_authorization  = true
  soft_delete_retention_days = 7
  purge_protection_enabled   = false
  tags                       = local.common_tags
}

data "azurerm_client_config" "current" {
  count = var.enable_key_vault ? 1 : 0
}

resource "azurerm_data_factory" "cit" {
  count               = var.enable_data_factory ? 1 : 0
  name                = "adf-${var.project_name}-${var.environment}"
  location            = azurerm_resource_group.cit[0].location
  resource_group_name = azurerm_resource_group.cit[0].name
  identity { type = "SystemAssigned" }
  tags = local.common_tags
}

resource "azurerm_data_factory_integration_runtime_self_hosted" "onprem" {
  count           = var.enable_data_factory ? 1 : 0
  name            = "ir-onprem-sql"
  data_factory_id = azurerm_data_factory.cit[0].id
}

resource "azurerm_databricks_workspace" "cit" {
  count                         = var.enable_databricks ? 1 : 0
  name                          = "dbw-${var.project_name}-${var.environment}"
  resource_group_name           = azurerm_resource_group.cit[0].name
  location                      = azurerm_resource_group.cit[0].location
  sku                           = "standard"
  managed_resource_group_name   = "rg-${var.project_name}-${var.environment}-dbw"
  public_network_access_enabled = false
  tags                          = local.common_tags
}

resource "azurerm_synapse_workspace" "cit" {
  count                                = var.enable_synapse && var.enable_storage ? 1 : 0
  name                                 = "syn-${var.project_name}-${var.environment}"
  resource_group_name                  = azurerm_resource_group.cit[0].name
  location                             = azurerm_resource_group.cit[0].location
  storage_data_lake_gen2_filesystem_id = azurerm_storage_data_lake_gen2_filesystem.layer2[0].id
  sql_administrator_login              = "synadmin"
  sql_administrator_login_password     = var.synapse_admin_password
  managed_virtual_network_enabled      = true
  identity { type = "SystemAssigned" }
  tags = local.common_tags
}

resource "terraform_data" "synapse_needs_storage" {
  lifecycle {
    precondition {
      condition     = !var.enable_synapse || var.enable_storage
      error_message = "enable_synapse requires enable_storage so layer2 exists."
    }
  }
}
