# Edge AI & AIOps Platform for Real-Time Smart City Infrastructure

> **Diploma in Artificial Intelligence Operations — EduQual Level 6**  
> Student: Ihsan Ullah | ihsan.uk1982@gmail.com

## Project Overview

This project implements an **Edge AI and AIOps platform** for real-time smart city infrastructure management. The system processes data locally on edge devices for ultra-low latency decision-making while integrating with centralized cloud systems for monitoring, analytics, and automation.

**Primary Use Case:** Traffic Management — Real-time vehicle and pedestrian detection at city intersections using lightweight AI models deployed on edge devices.

### Key Capabilities

- **Edge Computing** — K3s lightweight Kubernetes clusters running on edge nodes with Docker containers
- **AI at the Edge** — ONNX Runtime / TensorFlow Lite models for real-time traffic anomaly detection
- **AIOps Integration** — Prometheus + Grafana monitoring with AI-driven anomaly detection and automated incident response
- **Data Streaming** — Apache Kafka + Eclipse Mosquitto (MQTT) for real-time IoT data pipelines
- **Security & Compliance** — Keycloak RBAC, OPA policy enforcement, Falco runtime security, GDPR & ISO 27001 aligned

---

## Architecture Overview

```
+------------------------------------------------------------------+
|                    EDGE LAYER (K3s Cluster)                        |
|  +----------+   +-------------+   +-------------------------+    |
|  | IoT      |-->| MQTT Broker |-->| Edge AI Inference       |    |
|  | Sensors  |   | (Mosquitto) |   | (ONNX Runtime/TFLite)   |    |
|  +----------+   +-------------+   +-----------+-------------+    |
|                                                |                  |
|  +----------------------------------------------------+          |
|  | OpenTelemetry Collector --> Prometheus Agent         |          |
|  +----------------------------------------------------+          |
+-------------------------------|----------------------------------+
                                | Kafka / HTTPS (TLS 1.3)
+-------------------------------v----------------------------------+
|                   CLOUD LAYER (AWS Free Tier)                     |
|  +-----------+  +----------+  +------------------------------+   |
|  | Kafka     |->| Stream   |->| AIOps Engine                 |   |
|  | Cluster   |  | Processor|  | (Anomaly Detection +         |   |
|  +-----------+  +----------+  |  Auto-Remediation)           |   |
|                                +------------------------------+   |
|  +-----------+  +----------+  +------------------------------+   |
|  | Prometheus|->| Grafana  |  | Keycloak + OPA + Falco       |   |
|  | Server    |  | Dashboards| | (Security Layer)             |   |
|  +-----------+  +----------+  +------------------------------+   |
+------------------------------------------------------------------+
```

---

## Repository Structure

```
smart-city-aiops/
├── .github/workflows/           # CI/CD pipelines (GitHub Actions)
│   ├── ci.yml                   # Build, test, lint, security scan
│   ├── deploy.yml               # Deploy to AWS (Terraform + K3s)
│   └── security-scan.yml        # Trivy container scanning
├── infrastructure/
│   ├── terraform/               # AWS IaC (VPC, EC2, ECR, CloudWatch)
│   ├── k3s/                     # K3s cluster configs + manifests
│   └── docker/                  # Docker Compose for local dev
├── edge/                        # Edge computing services
├── ai-models/                   # ML models (anomaly + traffic)
├── data-pipeline/               # Kafka + MQTT streaming
├── aiops/                       # AIOps automation engine
├── observability/               # Prometheus, Grafana, OpenTelemetry
├── security/                    # Keycloak, OPA, Falco, GDPR, ISO27001
├── diagrams/                    # Architecture diagrams
├── docs/                        # Documentation
└── tests/                       # Unit + integration tests
```

---

## Quick Start (Local Development)

### Prerequisites

- Docker & Docker Compose v2+
- Python 3.10+
- Git

### 1. Clone & Setup

```bash
git clone https://github.com/<YOUR_USERNAME>/smart-city-aiops.git
cd smart-city-aiops
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

### 2. Start Infrastructure

```bash
cd infrastructure/docker
docker-compose up -d
```

### 3. Run Edge Simulator + AI Inference

```bash
python edge/sensor_simulator.py &
python edge/ai_inference.py
```

### 4. Access Dashboards

| Service    | URL                   | Credentials   |
|------------|-----------------------|---------------|
| Grafana    | http://localhost:3000 | admin / admin |
| Prometheus | http://localhost:9090 | —             |
| Keycloak   | http://localhost:8080 | admin / admin |

---

## Security & Compliance

### GDPR Compliance
- Data minimization at edge (only aggregated metrics sent to cloud)
- Consent management via Keycloak
- Auto-purge data retention (90 days)
- Right to erasure API

### ISO 27001 Controls
- A.9 Access Control — Keycloak RBAC
- A.10 Cryptography — TLS 1.3 + mTLS
- A.12 Operations Security — Falco runtime monitoring
- A.13 Communications Security — Encrypted channels

### RBAC Roles

| Role               | Permissions                               |
|--------------------|-------------------------------------------|
| city-admin         | Full access to all dashboards and configs |
| traffic-operator   | View traffic data, acknowledge alerts     |
| data-analyst       | Read-only analytics dashboards            |
| security-auditor   | View security logs and compliance reports |

---

## Applicable Standards

- **GDPR** — EU General Data Protection Regulation
- **ISO 27001** — Information Security Management
- **NIST IoT Cybersecurity** — IoT device security baseline
- **ETSI EN 303 645** — Consumer IoT security

---

## Testing

```bash
pytest tests/ -v
trivy image smart-city-edge:latest
```

## License

Academic project — Diploma in AI Operations (EduQual Level 6), Al Nafi International College.
