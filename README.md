# 🚀 Enterprise Cloud Platform & GitOps Infrastructure

[![CI/CD Platform Pipeline](https://github.com/mypsiblades/production-k8s-gitops-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/mypsiblades/production-k8s-gitops-platform/actions/workflows/ci.yml)
[![Terraform](https://img.shields.io/badge/IaC-Terraform_v1.7+-7B42BC?logo=terraform&logoColor=white)](https://www.terraform.io/)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-GKE_v1.28+-326CE5?logo=kubernetes&logoColor=white)](https://kubernetes.io/)
[![ArgoCD](https://img.shields.io/badge/GitOps-ArgoCD-EF7B42?logo=argo&logoColor=white)](https://argoproj.github.io/cd/)
[![Prometheus](https://img.shields.io/badge/Observability-Prometheus_&_Grafana-E6522C?logo=prometheus&logoColor=white)](https://prometheus.io/)
[![Python](https://img.shields.io/badge/SRE_Tooling-Python_3.11+-3776AB?logo=python&logoColor=white)](https://www.python.org/)

A production-grade, enterprise-scale Cloud Infrastructure and GitOps deployment platform engineered for financial-tier resilience, zero-trust security, and high-velocity continuous delivery.

Built by **Rolan Miller** ([LinkedIn](https://www.linkedin.com/in/rolan-miller-573001363/)).

---

## 🏛 Architecture Overview

```mermaid
graph TD
    subgraph GitOps_Control_Plane ["GitOps Control Plane"]
        GitRepo["GitHub Repository (Declarative State)"] -->|Webhook / Polling| ArgoCD["ArgoCD Controller"]
    end

    subgraph GCP ["Google Cloud Platform (VPC: 10.10.0.0/20)"]
        CloudNAT["Cloud Router & Cloud NAT"] -->|Outbound HTTPS| K8sApps
        
        subgraph GKE ["Private GKE Cluster (VPC-Native)"]
            ArgoCD -->|Syncs Manifests| K8sApps["Microservices: Payment Core"]
            K8sApps -->|Scraped by| Prometheus["Prometheus & Node Exporter"]
            Prometheus -->|Alerts on SLO Breach| Alertmanager["Alertmanager"]
            Alertmanager -->|PagerDuty / Slack| SRETeam["SRE On-Call"]
            Prometheus -->|Visualized in| Grafana["Grafana Dashboards"]
            
            K8sApps -->|Autoscaled by| HPA["Horizontal Pod Autoscaler (3-12 Pods)"]
            K8sApps -->|Managed via| WorkloadIdentity["GCP Workload Identity"]
        end
    end

    subgraph Public_Internet ["Public Internet"]
        Users["Client Traffic"] -->|HTTPS / TLS| CloudArmor["WAF & Cloud Armor"]
        CloudArmor -->|Ingress| NginxIngress["Nginx Ingress Controller"]
        NginxIngress -->|ClusterIP| K8sApps
    end
```

---

## 🎯 Key Architectural Pillars

### 1. Infrastructure as Code (Terraform)
* **Modular Design:** Reusable, parameterized modules for Networking (`VPC`, `Private Subnets`, `Cloud NAT`) and Compute (`Private GKE`, `Shielded Node Pools`).
* **VPC-Native Cluster:** Dedicated secondary IP address ranges for Pods (`10.20.0.0/16`) and Services (`10.30.0.0/20`), eliminating overlay encapsulation overhead.
* **Zero Public Node Exposure:** Nodes reside exclusively on private RFC1918 subnets. External outbound connectivity is mediated via Google Cloud NAT with error logging.
* **eBPF Datapath:** Enabled GKE `ADVANCED_DATAPATH` (Cilium eBPF) for line-rate packet filtering, high-throughput service routing, and kernel-level network telemetry.

### 2. Declarative GitOps (ArgoCD)
* **App-of-Apps Pattern:** A single root ArgoCD application (`k8s/argocd/root-application.yaml`) reconciles the entire cluster state from Git.
* **Automated Self-Healing:** Enabled `selfHeal: true` and `prune: true` to prevent configuration drift and guarantee strict Git auditability.
* **Zero-Downtime Rollouts:** Microservices use `RollingUpdate` with `maxSurge: 25%` and `maxUnavailable: 0` paired with `PodAntiAffinity` across failure zones.

### 3. Production SRE & Observability
* **Service Level Objectives (SLOs):**
  * **Availability SLO:** `99.9%` successful requests over a 30-day rolling window (`HighHttpErrorRate` triggers if 5xx errors exceed 1.0% over 2 minutes).
  * **Latency SLO:** `P99 Latency < 250ms` (`HighP99LatencyBreach` warning fires on sustained degradation).
* **Automated Scaling:** Horizontal Pod Autoscaler (`HPA`) dynamic scaling based on CPU (>70%) and Memory (>80%) with customizable stabilization cooldowns.

### 4. Custom SRE Automation (Python 3.11+)
Located in `services/health-monitor/`, this standalone service implements:
* **Token Bucket Rate Limiter:** A thread-safe, lock-synchronized token bucket algorithm with configurable refill intervals for API protection under high concurrent load.
* **SLI/SLO Calculation Engine:** Calculates exact `P50`, `P95`, and `P99` latency quantiles and availability ratios from raw probe metrics.
* **Prometheus Metric Exposition:** Native formatting compatible with Prometheus scraping protocols.

---

## 📁 Repository Structure

```
.
├── .github/workflows/          # GitHub Actions CI pipelines (IaC linting, Pytest, Docker)
├── terraform/
│   ├── modules/
│   │   ├── networking/         # VPC, Subnets, Cloud NAT, Firewall rules
│   │   └── gke-cluster/        # Private GKE cluster, Node Pools, Workload Identity
│   └── environments/prod/      # Production environment definition & tfvars
├── k8s/
│   ├── argocd/                 # GitOps root Application manifests
│   ├── apps/payment-service/   # Hardened deployment, service, HPA, ingress
│   └── observability/          # Prometheus SLO alerts and Grafana dashboards
├── services/health-monitor/    # SRE Python tooling with thread-safe rate limiter
│   ├── src/                    # Health engine & CLI
│   ├── tests/                  # Pytest test suite (100% pass)
│   └── Dockerfile              # Hardened multi-stage non-root container build
├── scripts/                    # Platform verification and benchmark scripts
└── README.md
```

---

## 🔒 Security & Compliance Hardening

1. **Least-Privilege Node IAM:** Worker nodes run under a dedicated Service Account restricted strictly to `logging.logWriter`, `monitoring.metricWriter`, and `monitoring.viewer`.
2. **Workload Identity:** Completely eliminates the need for downloading long-lived JSON service account keys into Kubernetes secrets.
3. **Container Hardening:**
   * Non-root user execution (`runAsNonRoot: true`, UID `10001`).
   * `readOnlyRootFilesystem: true` to prevent runtime tampering.
   * Dropped all Linux kernel capabilities (`capabilities: drop: ["ALL"]`).
   * Seccomp profile enforced as `RuntimeDefault`.

---

## 🚀 Quickstart & Verification

### Run SRE Diagnostic Suite Locally
You can run the end-to-end platform validation script directly on your terminal:

```bash
# Clone the repository
git clone https://github.com/mypsiblades/production-k8s-gitops-platform.git
cd production-k8s-gitops-platform

# Execute platform verification
./scripts/verify.sh
```

### Run Python SRE Unit Tests
```bash
cd services/health-monitor
python3 -m unittest discover tests
```

### Plan Production Infrastructure
```bash
cd terraform/environments/prod
terraform init
terraform plan
```

---

## 👨‍💻 Author

**Rolan Miller**  
*DevOps & Cloud Infrastructure Engineer*  
Düsseldorf, Germany  
[LinkedIn Profile](https://www.linkedin.com/in/rolan-miller-573001363/) • [GitHub](https://github.com/mypsiblades)
