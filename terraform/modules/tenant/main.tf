# Reference design: one GCP project per tenant, created from one module.
# Not applied to a live project and not validated with `terraform validate`
# in the environment where this was written (terraform was not installed).

resource "google_project" "tenant" {
  name            = "tenant-${var.tenant_id}"
  project_id      = "tenant-${var.tenant_id}"
  folder_id       = var.folder_id
  billing_account = var.billing_account
  labels = {
    tenant     = var.tenant_id
    data_class = "phi"
    managed_by = "terraform"
  }
}

# Only the allow-listed APIs are enabled, so nothing outside BAA scope is on by default.
resource "google_project_service" "api" {
  for_each           = toset(var.allowed_apis)
  project            = google_project.tenant.project_id
  service            = each.value
  disable_on_destroy = false
}

# Per-tenant encryption key (customer-managed), rotated every 90 days.
resource "google_kms_key_ring" "tenant" {
  project  = google_project.tenant.project_id
  name     = "tenant-keys"
  location = var.region
  depends_on = [google_project_service.api]
}

resource "google_kms_crypto_key" "data" {
  name            = "data-key"
  key_ring        = google_kms_key_ring.tenant.id
  rotation_period = "7776000s"
  lifecycle { prevent_destroy = true }
}

# Per-tenant service account with least-privilege roles, listed explicitly.
resource "google_service_account" "app" {
  project      = google_project.tenant.project_id
  account_id   = "tenant-app"
  display_name = "Tenant app (${var.tenant_id})"
}

resource "google_project_iam_member" "app_roles" {
  for_each = toset(["roles/datastore.user", "roles/storage.objectUser"])
  project  = google_project.tenant.project_id
  role     = each.value
  member   = "serviceAccount:${google_service_account.app.email}"
}

# Audit logs go to a central sink owned by the platform team.
resource "google_logging_project_sink" "audit" {
  project                = google_project.tenant.project_id
  name                   = "central-audit"
  destination            = var.central_log_bucket
  filter                 = "logName:\"cloudaudit.googleapis.com\""
  unique_writer_identity = true
}

# Budget and alerts on every project.
resource "google_billing_budget" "tenant" {
  billing_account = var.billing_account
  display_name    = "tenant-${var.tenant_id}"
  budget_filter {
    projects = ["projects/${google_project.tenant.number}"]
  }
  amount {
    specified_amount {
      currency_code = "USD"
      units         = tostring(var.monthly_budget_usd)
    }
  }
  dynamic "threshold_rules" {
    for_each = [0.5, 0.9, 1.0]
    content { threshold_percent = threshold_rules.value }
  }
}
