variable "project_id" {
  description = "The Google Cloud Project ID"
  type        = string
}

variable "region" {
  description = "GCP Region for networking resources"
  type        = string
  default     = "europe-west3"
}

variable "network_name" {
  description = "Base name for the VPC network and related components"
  type        = string
  default     = "cloud-platform-vpc"
}

variable "subnet_cidr" {
  description = "Primary CIDR range for nodes"
  type        = string
  default     = "10.10.0.0/20"
}

variable "pods_secondary_range_name" {
  description = "Name for the secondary IP range assigned to GKE Pods"
  type        = string
  default     = "gke-pods-range"
}

variable "pods_cidr" {
  description = "Secondary CIDR range for Pods (VPC-native)"
  type        = string
  default     = "10.20.0.0/16"
}

variable "services_secondary_range_name" {
  description = "Name for the secondary IP range assigned to GKE Services"
  type        = string
  default     = "gke-services-range"
}

variable "services_cidr" {
  description = "Secondary CIDR range for Services"
  type        = string
  default     = "10.30.0.0/20"
}
