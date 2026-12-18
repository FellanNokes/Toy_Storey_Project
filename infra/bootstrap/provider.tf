terraform {
  required_version = ">= 1.13"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.4"
    }
  }

  # Same storage account as the main config, different key:
  #   terraform init -backend-config=../backend.hcl -backend-config="key=bootstrap.tfstate"
  backend "azurerm" {}
}

provider "azurerm" {
  features {}
}
