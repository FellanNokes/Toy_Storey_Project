variable "location" {
  type    = string
  default = "austriaeast"
}

variable "resource_group_name" {
  description = "The resource group that is never destroyed (it also holds the Terraform state)."
  type        = string
  default     = "rg-toystorey-tfstate"
}

variable "github_repository" {
  description = "owner@id/repo@id that is allowed to log in as the identity (GitHub's immutable OIDC subject format)."
  type        = string
  default     = "FellanNokes@70801879/Toy_Storey_Project@1410173555"
}

variable "github_branch" {
  description = "Only workflows running on this branch can log in."
  type        = string
  default     = "main"
}
