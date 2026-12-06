variable "project_id" {
  description = "Target GCP Project ID"
  type        = string
}

variable "region" {
  description = "Primary GCP Region (e.g. europe-west3 - Frankfurt)"
  type        = string
  default     = "europe-west3"
}

variable "environment" {
  description = "Environment identifier"
  type        = string
  default     = "prod"
}

variable "subnet_cidr" {
  description = "Primary CIDR range for nodes"
  type        = string
  default     = "10.10.0.0/20"
}

variable "pods_cidr" {
  description = "Secondary range for Kubernetes Pods"
  type        = string
  default     = "10.20.0.0/16"
}

variable "services_cidr" {
  description = "Secondary range for Kubernetes Services"
  type        = string
  default     = "10.30.0.0/20"
}

variable "machine_type" {
  description = "Machine type for production worker nodes"
  type        = string
  default     = "e2-standard-4"
}

variable "min_node_count" {
  description = "Minimum nodes in autoscaling group"
  type        = number
  default     = 2
}

variable "max_node_count" {
  description = "Maximum nodes in autoscaling group"
  type        = number
  default     = 6
}
