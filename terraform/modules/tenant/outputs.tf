output "project_id" { value = google_project.tenant.project_id }
output "app_service_account" { value = google_service_account.app.email }
output "kms_key_id" { value = google_kms_crypto_key.data.id }
