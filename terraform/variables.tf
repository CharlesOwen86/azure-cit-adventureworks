variable "project_name" {
  type        = string
  description = "Short prefix for Azure resource names."
  default     = "citaw"
}

variable "environment" {
  type        = string
  description = "Workspace-style environment name (dev or prod)."
  default     = "dev"

  validation {
    condition     = contains(["dev", "prod"], var.environment)
    error_message = "environment must be dev or prod."
  }
}

variable "location" {
  type    = string
  default = "eastus"
}

variable "sql_server" {
  type        = string
  description = "On-prem SQL hostname (metadata only)."
  default     = "onprem-sql.ridgeway.local"
}

variable "sql_database" {
  type    = string
  default = "AdventureWorksLT"
}

variable "enable_storage" {
  type        = bool
  description = "Create ADLS Gen2 with layer1 and layer2 containers. Default off."
  default     = false
}

variable "enable_key_vault" {
  type        = bool
  description = "Create Key Vault. Default off."
  default     = false
}

variable "enable_data_factory" {
  type        = bool
  description = "Create Data Factory + self-hosted IR stub. Default off."
  default     = false
}

variable "enable_databricks" {
  type        = bool
  description = "Create Databricks workspace. Default off."
  default     = false
}

variable "enable_synapse" {
  type        = bool
  description = "Create Synapse workspace. Default off."
  default     = false
}

variable "synapse_admin_password" {
  type        = string
  description = "Only used when enable_synapse=true. Leave empty locally. Set via TF_VAR, never commit."
  default     = ""
  sensitive   = true
}

variable "tags" {
  type    = map(string)
  default = {}
}
