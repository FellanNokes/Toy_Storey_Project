variable "location" {
  type    = string
  default = "switzerlandnorth"
}

variable "resource_group_name" {
  description = "The resource group that is never destroyed (it also holds the Terraform state)."
  type        = string
  default     = "rg-toystorey-tfstate"
}

variable "github_repository" {
  description = "owner/repo that is allowed to log in as the identity."
  type        = string
  default     = "FellanNokes/Toy_Storey_Project"
}

variable "github_branch" {
  description = "Only workflows running on this branch can log in."
  type        = string
  default     = "main"
}
