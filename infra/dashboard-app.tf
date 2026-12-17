# Streamlit dashboard. External ingress: this is the public URL.
resource "azurerm_container_app" "dashboard" {
  name                         = "${var.project_name}-dashboard"
  resource_group_name          = azurerm_resource_group.rg.name
  container_app_environment_id = azurerm_container_app_environment.env.id
  revision_mode                = "Single"
  workload_profile_name        = "Consumption"

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.acr_pull.id]
  }

  registry {
    server   = azurerm_container_registry.acr.login_server
    identity = azurerm_user_assigned_identity.acr_pull.id
  }

  template {
    min_replicas = 0
    max_replicas = 1

    container {
      name   = "dashboard"
      image  = "${azurerm_container_registry.acr.login_server}/dashboard:${var.image_tag}"
      cpu    = 0.5
      memory = "1Gi"

      env {
        name  = "API_URL"
        value = "https://${azurerm_container_app.backend.ingress[0].fqdn}"
      }

      liveness_probe {
        transport = "HTTP"
        port      = 8501
        path      = "/_stcore/health"
      }
    }
  }

  ingress {
    external_enabled = true
    target_port      = 8501
    transport        = "auto" # Streamlit needs websockets, auto supports them

    traffic_weight {
      percentage      = 100
      latest_revision = true
    }
  }

  lifecycle {
    ignore_changes = [template[0].container[0].image] # CD owns the image after the first apply
  }

  depends_on = [azurerm_role_assignment.acr_pull]
}
