terraform {
  required_version = ">= 1.5.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }

  # Production backend (GCS bucket for remote state locking)
  # backend "gcs" {
  #   bucket = "tf-state-production-infra"
  #   prefix = "environments/prod"
  # }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

# 1. Enterprise VPC & Private Subnets
module "networking" {
  source = "../../modules/networking"

  project_id    = var.project_id
  region        = var.region
  network_name  = "${var.environment}-platform-vpc"
  subnet_cidr   = var.subnet_cidr
  pods_cidr     = var.pods_cidr
  services_cidr = var.services_cidr
}

# 2. High-Availability Private GKE Cluster
module "kubernetes" {
  source = "../../modules/gke-cluster"

  project_id          = var.project_id
  region              = var.region
  environment         = var.environment
  cluster_name        = "${var.environment}-k8s-cluster"
  vpc_id              = module.networking.vpc_id
  subnet_id           = module.networking.subnet_id
  pods_range_name     = module.networking.pods_range_name
  services_range_name = module.networking.services_range_name

  machine_type   = var.machine_type
  min_node_count = var.min_node_count
  max_node_count = var.max_node_count
}

output "cluster_name" {
  description = "Deployed GKE Cluster Name"
  value       = module.kubernetes.cluster_name
}

output "network_name" {
  description = "Deployed VPC Network Name"
  value       = module.networking.vpc_name
}
