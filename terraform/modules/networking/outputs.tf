output "vpc_id" {
  description = "The ID of the created VPC"
  value       = google_compute_network.vpc.id
}

output "vpc_name" {
  description = "The Name of the created VPC"
  value       = google_compute_network.vpc.name
}

output "subnet_id" {
  description = "The ID of the primary subnetwork"
  value       = google_compute_subnetwork.subnet.id
}

output "subnet_name" {
  description = "The Name of the primary subnetwork"
  value       = google_compute_subnetwork.subnet.name
}

output "pods_range_name" {
  description = "The secondary range name for GKE Pods"
  value       = google_compute_subnetwork.subnet.secondary_ip_range[0].range_name
}

output "services_range_name" {
  description = "The secondary range name for GKE Services"
  value       = google_compute_subnetwork.subnet.secondary_ip_range[1].range_name
}
