variable "location" {
  description = "Azure region. Student subscriptions only allow some regions."
  type        = string
  default     = "switzerlandnorth"
}

variable "project_name" {
  description = "Prefix for all resource names (lowercase letters and digits only)."
  type        = string
  default     = "toystorey"
}

variable "resource_group_name" {
  type    = string
  default = "rg-toystorey"
}

variable "image_tag" {
  description = "Image tag used when the container apps are created. After that, CD owns the image."
  type        = string
  default     = "latest"
}

# ---------- Snowflake (backend) ----------

variable "snowflake_account" {
  type = string
}

variable "snowflake_user" {
  type = string
}

variable "snowflake_password" {
  type      = string
  sensitive = true
}

variable "snowflake_warehouse" {
  type = string
}

variable "snowflake_database" {
  type = string
}

variable "snowflake_role" {
  description = "Role that can only read the marts schema."
  type        = string
}

variable "marts_schema" {
  type    = string
  default = "marts"
}

# ------------ Github ------------

variable "github_identity_name" {
  description = "Managed identity for GitHub Actions, created in infra/bootstrap."
  type        = string
  default     = "toystorey-github-actions"
}

variable "github_identity_resource_group" {
  type    = string
  default = "rg-toystorey-tfstate"
}
