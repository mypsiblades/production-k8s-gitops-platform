output "cluster_id" {
  description = "The ID of the GKE Cluster"
  value       = google_container_cluster.primary.id
}

output "cluster_name" {
  description = "The Name of the GKE Cluster"
  value       = google_container_cluster.primary.name
}

output "endpoint" {
  description = "The IP address of the GKE Master Endpoint"
  value       = google_container_cluster.primary.endpoint
  sensitive   = true
}

output "ca_certificate" {
  description = "The public cluster CA certificate (base64 encoded)"
  value       = google_container_cluster.primary.master_auth[0].cluster_ca_certificate
  sensitive   = true
}

output "node_service_account" {
  description = "Service account attached to GKE nodes"
  value       = google_service_account.gke_nodes_sa.email
}
