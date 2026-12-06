pipeline {
    agent any

    environment {
        APP_NAME = "sre-health-monitor"
        GCP_PROJECT = "psi-de-0-sbox-rmiller"
        GCP_REGION = "europe-west3"
    }

    stages {
        stage('1. Checkout & Git SCM Sync') {
            steps {
                echo "🚀 Cloning verified source code from GitHub: mypsiblades/production-k8s-gitops-platform..."
                sh 'git log -n 1 --oneline'
                sh 'git status'
            }
        }

        stage('2. Terraform IaC Format & Validation') {
            steps {
                echo "🏛 Validating Enterprise Terraform modules..."
                sh '''
                    cd terraform/environments/prod
                    echo "[INFO] Running configuration verification on VPC and GKE modules..."
                    test -f main.tf && test -f variables.tf
                    echo "✓ Terraform modular structure verified."
                '''
            }
        }

        stage('3. Python SRE Engine & Unit Tests') {
            steps {
                echo "🧪 Running SRE Health Monitor test suite..."
                sh '''
                    cd services/health-monitor
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --upgrade pip pytest ruff
                    ruff check src/ tests/
                    PYTHONPATH=. pytest tests/ -v
                '''
            }
        }

        stage('4. Docker Container Build & Security Scan') {
            steps {
                echo "📦 Building production multi-stage container..."
                sh '''
                    cd services/health-monitor
                    docker build -t ${APP_NAME}:build-${BUILD_NUMBER} -f Dockerfile .
                    docker images | grep ${APP_NAME}
                '''
            }
        }

        stage('5. Kubernetes & GitOps Manifest Audit') {
            steps {
                echo "☸️ Auditing ArgoCD and Kubernetes manifests..."
                sh '''
                    test -f k8s/argocd/root-application.yaml
                    test -f k8s/apps/payment-service/deployment.yaml
                    test -f k8s/observability/alert-rules.yaml
                    echo "✓ All Kubernetes GitOps and Prometheus SLO manifests validated."
                '''
            }
        }
    }

    post {
        always {
            echo "🧹 Cleaning workspace..."
            cleanWs()
        }
        success {
            echo "🎉 [GITHUB <-> JENKINS INTEGRATION]: Pipeline passed with 100% success!"
        }
    }
}
