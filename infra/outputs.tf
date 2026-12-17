output "resource_group_name" {
  value = azurerm_resource_group.rg.name
}

output "acr_name" {
  value = azurerm_container_registry.acr.name
}

output "acr_login_server" {
  value = azurerm_container_registry.acr.login_server
}

output "environment_name" {
  value = azurerm_container_app_environment.env.name
}

output "backend_app_name" {
  value = azurerm_container_app.backend.name
}

output "backend_internal_url" {
  value = "https://${azurerm_container_app.backend.ingress[0].fqdn}"
}

output "dashboard_app_name" {
  value = azurerm_container_app.dashboard.name
}

output "dashboard_url" {
  value = "https://${azurerm_container_app.dashboard.ingress[0].fqdn}"
}
