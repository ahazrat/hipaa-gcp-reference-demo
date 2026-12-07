variable "tenant_id" {
  type        = string
  description = "Short lowercase tenant id, used in the project id and labels."
}
variable "folder_id" {
  type        = string
  description = "Dedicated GCP folder that holds all tenant projects."
}
variable "billing_account" { type = string }
variable "region" {
  type    = string
  default = "us-central1"
}
variable "allowed_apis" {
  type        = list(string)
  description = "Only services on Google's current HIPAA-covered products list. Verify the list against Google's BAA documentation before use; this repo does not assert coverage."
}
variable "central_log_bucket" {
  type        = string
  description = "Destination for the central audit log sink, as logging.googleapis.com/projects/P/locations/L/buckets/B or a storage bucket path."
}
variable "monthly_budget_usd" {
  type    = number
  default = 200
}
