variable "project_id" {
  description = "The Google Cloud Project ID"
  type        = string
}

variable "region" {
  description = "GCP Region for GKE cluster"
  type        = string
  default     = "europe-west3"
}

variable "cluster_name" {
  description = "The name of the GKE cluster"
  type        = string
  default     = "primary-production-cluster"
}

variable "environment" {
  description = "Deployment environment (e.g. prod, staging, dev)"
  type        = string
  default     = "prod"
}

variable "vpc_id" {
  description = "The VPC network ID hosting the cluster"
  type        = string
}

variable "subnet_id" {
  description = "The subnetwork ID hosting the cluster"
  type        = string
}

variable "pods_range_name" {
  description = "Secondary IP range name for Pods"
  type        = string
}

variable "services_range_name" {
  description = "Secondary IP range name for Services"
  type        = string
}

variable "master_ipv4_cidr" {
  description = "The IP range in CIDR notation for the master network"
  type        = string
  default     = "172.16.0.0/28"
}

variable "machine_type" {
  description = "Compute Engine machine type for cluster nodes"
  type        = string
  default     = "e2-standard-4"
}

variable "disk_size_gb" {
  description = "Boot disk size in GB for cluster nodes"
  type        = number
  default     = 100
}

variable "min_node_count" {
  description = "Minimum number of nodes in the autoscaling node pool"
  type        = number
  default     = 2
}

variable "max_node_count" {
  description = "Maximum number of nodes in the autoscaling node pool"
  type        = number
  default     = 6
}
