# Standard Container Apps environment, NOT express.
# Naming a Consumption workload profile makes Azure create a workload profiles environment.
# Without it Azure can create an express environment, which drops the ACR registry settings.
# The mode can never change after creation: if it becomes express, destroy and recreate it.
# Check after the first apply (see README.md):
#   az containerapp env show -n toystorey-cae -g rg-toystorey --query properties.environmentMode -o tsv
resource "azurerm_container_app_environment" "env" {
  name                       = "${var.project_name}-cae"
  resource_group_name        = azurerm_resource_group.rg.name
  location                   = azurerm_resource_group.rg.location
  log_analytics_workspace_id = azurerm_log_analytics_workspace.logs.id

  workload_profile {
    name                  = "Consumption"
    workload_profile_type = "Consumption"
  }
}
