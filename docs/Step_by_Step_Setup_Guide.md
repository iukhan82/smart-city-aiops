# Smart City Edge AI & AIOps Platform
# Complete Step-by-Step Setup & Run Guide

> **Estimated Total Setup Time:** 2-3 hours (Day 1)
> **Platform:** Windows 10/11, macOS, or Ubuntu 22.04+
> **AWS:** Free Tier Account

---

## TABLE OF CONTENTS

- Phase 1: Prerequisites Installation (45 min)
- Phase 2: Project Setup & GitHub (20 min)
- Phase 3: Run Locally with Docker Compose (30 min)
- Phase 4: Run Edge Simulator & AI Inference (15 min)
- Phase 5: Access Dashboards & Verify (15 min)
- Phase 6: Train the AI Model (10 min)
- Phase 7: Deploy to AWS Free Tier (45 min)
- Phase 8: K3s Kubernetes Deployment (30 min)
- Phase 9: Security Setup (20 min)
- Phase 10: Prepare for Presentation (Ongoing)
- Troubleshooting Guide

---

## PHASE 1: PREREQUISITES INSTALLATION
**Time: ~45 minutes**

### Step 1.1 — Install Docker Desktop

**Windows:**
1. Go to https://docs.docker.com/desktop/install/windows-install/
2. Download Docker Desktop for Windows
3. Run the installer — enable WSL 2 when prompted
4. Restart your computer
5. Open Docker Desktop and wait for it to start

**macOS:**
1. Go to https://docs.docker.com/desktop/install/mac-install/
2. Download for your chip (Apple Silicon or Intel)
3. Drag Docker to Applications
4. Open Docker Desktop and grant permissions

**Ubuntu:**
```bash
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
# Log out and back in, then verify:
docker --version
docker compose version
```

**Verify Docker is working:**
```bash
docker --version
# Expected: Docker version 24.x or newer

docker compose version
# Expected: Docker Compose version v2.x

docker run hello-world
# Expected: "Hello from Docker!" message
```

### Step 1.2 — Install Python 3.10+

**Windows:**
1. Download from https://www.python.org/downloads/
2. IMPORTANT: Check "Add Python to PATH" during installation
3. Open Command Prompt and verify:
```bash
python --version
pip --version
```

**macOS:**
```bash
brew install python@3.11
```

**Ubuntu:**
```bash
sudo apt update && sudo apt install -y python3 python3-pip python3-venv
```

### Step 1.3 — Install Git

**Windows:**
1. Download from https://git-scm.com/download/win
2. Use default settings during installation

**macOS:**
```bash
brew install git
```

**Ubuntu:**
```bash
sudo apt install -y git
```

**Configure Git (all platforms):**
```bash
git config --global user.name "Ihsan Ullah"
git config --global user.email "ihsan.uk1982@gmail.com"
```

### Step 1.4 — Install Terraform

**Windows:**
1. Download from https://developer.hashicorp.com/terraform/downloads
2. Extract the zip and add terraform.exe to your PATH

**macOS:**
```bash
brew install terraform
```

**Ubuntu:**
```bash
sudo apt install -y gnupg software-properties-common
wget -O- https://apt.releases.hashicorp.com/gpg | sudo gpg --dearmor -o /usr/share/keyrings/hashicorp.gpg
echo "deb [signed-by=/usr/share/keyrings/hashicorp.gpg] https://apt.releases.hashicorp.com $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/hashicorp.list
sudo apt update && sudo apt install terraform
```

**Verify:**
```bash
terraform --version
```

### Step 1.5 — Install AWS CLI

**Windows:**
1. Download from https://awscli.amazonaws.com/AWSCLIV2.msi
2. Run the installer

**macOS:**
```bash
brew install awscli
```

**Ubuntu:**
```bash
sudo apt install -y awscli
```

**Configure AWS credentials:**
```bash
aws configure
# Enter your AWS Access Key ID
# Enter your AWS Secret Access Key
# Default region: us-east-1
# Default output format: json
```

---

## PHASE 2: PROJECT SETUP & GITHUB
**Time: ~20 minutes**

### Step 2.1 — Extract the Project

1. Download the `smart-city-aiops.zip` file I provided
2. Extract it to a folder on your computer
3. Open a terminal and navigate to it:

```bash
cd ~/smart-city-aiops
# or wherever you extracted it
```

### Step 2.2 — Create Python Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate

# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2.3 — Create GitHub Repository

1. Go to https://github.com/new
2. Repository name: `smart-city-aiops`
3. Description: `Edge AI & AIOps Platform for Real-Time Smart City Infrastructure`
4. Set to **Public**
5. Do NOT initialize with README (we already have one)
6. Click "Create repository"

### Step 2.4 — Push Code to GitHub

```bash
cd ~/smart-city-aiops

# Initialize git repo
git init

# Add all files
git add .

# First commit
git commit -m "Initial commit: Edge AI & AIOps Smart City Platform

- Edge computing with K3s, Docker, MQTT (Mosquitto)
- AI inference engine with ONNX Runtime anomaly detection
- Data pipeline with Apache Kafka
- AIOps automation with response playbooks
- Observability: Prometheus, Grafana, OpenTelemetry
- Security: Keycloak RBAC, OPA, Falco, Trivy
- GDPR & ISO 27001 compliance documentation
- Terraform IaC for AWS free tier
- GitHub Actions CI/CD pipelines"

# Connect to GitHub (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/smart-city-aiops.git

# Push
git branch -M main
git push -u origin main
```

### Step 2.5 — Verify on GitHub

1. Go to `https://github.com/YOUR_USERNAME/smart-city-aiops`
2. Confirm all folders and files are visible
3. Check that the README renders properly

---

## PHASE 3: RUN LOCALLY WITH DOCKER COMPOSE
**Time: ~30 minutes (includes image downloads)**

### Step 3.1 — Start All Services

```bash
cd ~/smart-city-aiops/infrastructure/docker

# Start all services in background
docker compose up -d

# This will download and start:
# - Mosquitto (MQTT broker)
# - Zookeeper + Kafka (data streaming)
# - Prometheus (metrics)
# - Grafana (dashboards)
# - Keycloak (identity/RBAC)
# - OpenTelemetry Collector
```

**First run will take 10-15 minutes** to download all Docker images.

### Step 3.2 — Verify All Services Are Running

```bash
docker compose ps
```

**Expected output — all services should show "Up":**
```
NAME              STATUS    PORTS
grafana           Up        0.0.0.0:3000->3000/tcp
kafka             Up        0.0.0.0:9092->9092/tcp
keycloak          Up        0.0.0.0:8080->8080/tcp
mosquitto         Up        0.0.0.0:1883->1883/tcp
otel-collector    Up        0.0.0.0:4317->4317/tcp
prometheus        Up        0.0.0.0:9090->9090/tcp
zookeeper         Up        2181/tcp
```

### Step 3.3 — Create Kafka Topics

```bash
# Enter the Kafka container
docker exec -it kafka bash

# Create topics
kafka-topics --create --bootstrap-server localhost:9092 \
  --topic smartcity.traffic.events --partitions 4 --replication-factor 1

kafka-topics --create --bootstrap-server localhost:9092 \
  --topic smartcity.traffic.alerts --partitions 2 --replication-factor 1

kafka-topics --create --bootstrap-server localhost:9092 \
  --topic smartcity.traffic.aggregated --partitions 4 --replication-factor 1

kafka-topics --create --bootstrap-server localhost:9092 \
  --topic smartcity.aiops.actions --partitions 2 --replication-factor 1

# Verify topics
kafka-topics --list --bootstrap-server localhost:9092

# Exit container
exit
```

### Step 3.4 — Test MQTT Broker

```bash
# In one terminal — subscribe to test:
docker exec -it mosquitto mosquitto_sub -t "smartcity/traffic/#" -v

# In another terminal — publish a test message:
docker exec -it mosquitto mosquitto_pub -t "smartcity/traffic/INT-001" -m '{"test": true}'

# You should see the message appear in the first terminal
# Press Ctrl+C to stop subscribing
```

---

## PHASE 4: RUN EDGE SIMULATOR & AI INFERENCE
**Time: ~15 minutes**

### Step 4.1 — Start the Traffic Sensor Simulator

Open a new terminal:

```bash
cd ~/smart-city-aiops
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Run the sensor simulator
python edge/sensor_simulator.py
```

**You should see output like this:**
```
2026-05-10 14:30:00 [INFO] Connected to MQTT Broker successfully
2026-05-10 14:30:00 [INFO] Starting traffic sensor simulator for 4 intersections
2026-05-10 14:30:00 [INFO] [INT-001] vehicles=12 peds=6 speed=43.2km/h occupancy=38.5%
2026-05-10 14:30:00 [INFO] [INT-002] vehicles=18 peds=9 speed=38.1km/h occupancy=45.2%
2026-05-10 14:30:00 [INFO] [INT-003] vehicles=8 peds=3 speed=52.7km/h occupancy=28.1%
2026-05-10 14:30:00 [INFO] [INT-004] vehicles=15 peds=11 speed=35.6km/h occupancy=42.8%
2026-05-10 14:30:05 [INFO] [INT-001] vehicles=65 peds=4 speed=3.1km/h occupancy=94.2% *** ANOMALY: congestion ***
```

**Keep this terminal running.** The simulator generates data every 5 seconds.

### Step 4.2 — Start the AI Inference Engine

Open another new terminal:

```bash
cd ~/smart-city-aiops
source venv/bin/activate

# Run the AI inference engine
python edge/ai_inference.py
```

**Expected output:**
```
2026-05-10 14:31:00 [INFO] Prometheus metrics available at :8000/metrics
2026-05-10 14:31:00 [INFO] Edge AI Inference Engine started, listening for sensor data...
2026-05-10 14:31:05 [WARNING] ANOMALY DETECTED at INT-001 | score=0.750 | latency=2.3ms | action=extend_green_phase
```

### Step 4.3 — Start the Stream Processor

Open another terminal:

```bash
cd ~/smart-city-aiops
source venv/bin/activate

python data-pipeline/stream_processor.py
```

### Step 4.4 — Verify Prometheus Metrics

Open your browser and go to:
```
http://localhost:8000/metrics
```

You should see metrics like:
```
edge_inference_total{intersection="INT-001"} 42.0
edge_anomaly_detected_total{intersection="INT-001",type="congestion"} 3.0
edge_vehicle_count{intersection="INT-001"} 12.0
edge_inference_latency_seconds_bucket{...}
```

---

## PHASE 5: ACCESS DASHBOARDS & VERIFY
**Time: ~15 minutes**

### Step 5.1 — Grafana Dashboard

1. Open browser: **http://localhost:3000**
2. Login: `admin` / `admin`
3. Skip password change (or set a new one)
4. Go to: Dashboards → Smart City → Traffic Overview
5. You should see live graphs of vehicle counts, pedestrian counts, and anomaly rates

**If the dashboard is empty:**
- Click the gear icon → Data Sources → Add data source
- Select Prometheus
- URL: `http://prometheus:9090`
- Click "Save & Test"
- Import the dashboard from `observability/grafana/dashboards/traffic-overview.json`

### Step 5.2 — Prometheus

1. Open browser: **http://localhost:9090**
2. In the query box, type: `edge_vehicle_count`
3. Click "Execute"
4. Switch to "Graph" tab to see the time series
5. Try these queries:
   - `edge_anomaly_detected_total` — total anomalies
   - `rate(edge_inference_total[5m])` — inference rate
   - `histogram_quantile(0.95, edge_inference_latency_seconds_bucket)` — p95 latency

### Step 5.3 — Keycloak

1. Open browser: **http://localhost:8080**
2. Login: `admin` / `admin`
3. This is where RBAC roles are managed
4. You can import the realm config later from `security/keycloak/realm-config.json`

### Step 5.4 — Take Screenshots

**IMPORTANT for your presentation:** Take screenshots of:
- Grafana dashboard with live data
- Prometheus query results
- Keycloak admin console
- Terminal showing sensor simulator with anomaly detection
- Terminal showing AI inference with alerts

Save these in the `diagrams/` folder for your presentation.

---

## PHASE 6: TRAIN THE AI MODEL
**Time: ~10 minutes**

### Step 6.1 — Train the Anomaly Detection Model

```bash
cd ~/smart-city-aiops
source venv/bin/activate

# Install training dependencies
pip install scikit-learn joblib

# Train the model
python ai-models/model_trainer.py
```

**Expected output:**
```
INFO:root:Generating training data...
INFO:root:Training Isolation Forest model...
INFO:root:Normal accuracy: 95.24%
INFO:root:Anomaly detection rate: 91.20%
INFO:root:Model saved to ai-models/anomaly_detector/
```

### Step 6.2 — Export to ONNX (Optional)

```bash
pip install skl2onnx

# Re-run the trainer (it auto-exports ONNX)
python ai-models/model_trainer.py
```

This creates `ai-models/anomaly_detector/model.onnx` — a portable model file that runs on any edge device via ONNX Runtime.

### Step 6.3 — Run Unit Tests

```bash
cd ~/smart-city-aiops
python -m pytest tests/ -v
```

**Expected: All 7 tests pass:**
```
tests/test_anomaly_detector.py::test_normal_traffic PASSED
tests/test_anomaly_detector.py::test_congestion_detected PASSED
tests/test_anomaly_detector.py::test_pedestrian_surge_detected PASSED
tests/test_anomaly_detector.py::test_feature_extraction PASSED
tests/test_anomaly_response.py::test_congestion_playbook PASSED
tests/test_anomaly_response.py::test_accident_playbook PASSED
tests/test_anomaly_response.py::test_unknown_anomaly_fallback PASSED
```

---

## PHASE 7: DEPLOY TO AWS FREE TIER
**Time: ~45 minutes**

### Step 7.1 — Create AWS Key Pair

```bash
aws ec2 create-key-pair \
  --key-name smartcity-key \
  --query 'KeyMaterial' \
  --output text > smartcity-key.pem

# Set permissions (macOS/Linux)
chmod 400 smartcity-key.pem

# Windows: Right-click → Properties → Security → Advanced
# Remove all users except your account
```

### Step 7.2 — Deploy with Terraform

```bash
cd ~/smart-city-aiops/infrastructure/terraform

# Initialize Terraform
terraform init

# Preview what will be created
terraform plan

# Deploy (type 'yes' when prompted)
terraform apply
```

**This creates (all free tier eligible):**
- VPC with public subnet
- Security group with SSH, Grafana, Prometheus access
- t2.micro EC2 instance (750 hrs/month free)
- ECR repository for Docker images
- CloudWatch log group

### Step 7.3 — Note Your Outputs

After `terraform apply` completes, note these values:
```
edge_server_public_ip = "54.xxx.xxx.xxx"
ecr_repository_url = "123456789.dkr.ecr.us-east-1.amazonaws.com/smart-city-edge"
vpc_id = "vpc-xxxxxxxxx"
```

### Step 7.4 — SSH into EC2 and Start Services

```bash
# Connect to your EC2 instance
ssh -i smartcity-key.pem ubuntu@<YOUR_PUBLIC_IP>

# On the EC2 instance, clone your repo
git clone https://github.com/YOUR_USERNAME/smart-city-aiops.git
cd smart-city-aiops

# Start Docker services
cd infrastructure/docker
docker compose up -d

# Start edge services
cd ~/smart-city-aiops
pip3 install -r requirements.txt --break-system-packages
python3 edge/sensor_simulator.py &
python3 edge/ai_inference.py &
```

### Step 7.5 — Access Cloud Dashboards

Now access Grafana from your browser:
```
http://<YOUR_PUBLIC_IP>:3000
```

**IMPORTANT:** After your demo, destroy AWS resources to avoid charges:
```bash
cd ~/smart-city-aiops/infrastructure/terraform
terraform destroy
# Type 'yes' to confirm
```

---

## PHASE 8: K3S KUBERNETES DEPLOYMENT (OPTIONAL)
**Time: ~30 minutes**

### Step 8.1 — Install K3s Locally

**macOS/Linux:**
```bash
curl -sfL https://get.k3s.io | sh -

# Verify
sudo kubectl get nodes
```

**Windows:** Use WSL2 Ubuntu, then run the same command.

### Step 8.2 — Deploy Application

```bash
cd ~/smart-city-aiops

# Create namespace
sudo kubectl apply -f infrastructure/k3s/namespace.yml

# Deploy edge inference service
sudo kubectl apply -f infrastructure/k3s/edge-inference-deployment.yml

# Apply HPA (auto-scaling)
sudo kubectl apply -f infrastructure/k3s/hpa.yml

# Verify pods are running
sudo kubectl get pods -n smartcity
sudo kubectl get services -n smartcity
sudo kubectl get hpa -n smartcity
```

### Step 8.3 — Monitor Kubernetes

```bash
# Watch pods in real-time
sudo kubectl get pods -n smartcity -w

# Check logs
sudo kubectl logs -n smartcity deployment/edge-inference -f

# Describe pod for debugging
sudo kubectl describe pod -n smartcity -l app=edge-inference
```

---

## PHASE 9: SECURITY SETUP
**Time: ~20 minutes**

### Step 9.1 — Configure Keycloak RBAC

1. Open **http://localhost:8080** and login as `admin/admin`
2. Click "Create Realm" → Import → upload `security/keycloak/realm-config.json`
3. This creates the `smart-city` realm with 4 roles:
   - `city-admin` — full access
   - `traffic-operator` — view traffic + acknowledge alerts
   - `data-analyst` — read-only analytics
   - `security-auditor` — view logs + compliance reports
4. Two test users are created: `operator1` and `analyst1`

### Step 9.2 — Verify OPA Policies

```bash
# If you have OPA installed:
# Download from https://www.openpolicyagent.org/docs/latest/#running-opa

# Test the policy
opa eval -d security/opa/traffic_policy.rego \
  -i '{"user":{"role":"traffic-operator"},"action":"view","resource":{"type":"traffic_data"}}' \
  'data.smartcity.traffic.allow'

# Expected: true
```

### Step 9.3 — Run Trivy Security Scan

```bash
# Install Trivy
# macOS:
brew install trivy

# Ubuntu:
sudo apt install -y trivy

# Scan the edge container image
docker build -t smart-city-edge:latest -f edge/Dockerfile .
trivy image smart-city-edge:latest
```

---

## PHASE 10: PREPARE FOR PRESENTATION
**Time: Ongoing (Week 2)**

### Step 10.1 — Practice the Live Demo

Your demo flow should be:

1. Show the GitHub repository structure
2. Run `docker compose up -d` (or show it already running)
3. Start sensor simulator — show live data in terminal
4. Start AI inference — show anomaly detection in action
5. Open Grafana — show live dashboard with real-time metrics
6. Open Prometheus — show a query for anomaly rates
7. Open Keycloak — show RBAC roles
8. Show the architecture diagram
9. Walk through the security stack (GDPR + ISO 27001 docs)

### Step 10.2 — Key Points for the Interview (30-40 min Q&A)

Be ready to explain:

**Architecture Decisions:**
- Why K3s over full Kubernetes? (Lightweight for edge devices, <512MB RAM)
- Why MQTT + Kafka? (MQTT for device-level pub/sub, Kafka for reliable cloud streaming)
- Why ONNX Runtime? (Cross-platform, optimized for CPU inference on edge)

**Failure Scenarios:**
- What if the MQTT broker goes down? (Self-healing orchestrator auto-restarts)
- What if Kafka is unreachable? (Edge agent buffers locally, retries with backoff)
- What if the AI model produces false positives? (Rule-based fallback + cooldown timer)

**Security:**
- How is data encrypted? (TLS 1.3 in transit, AES-256 at rest)
- How is access controlled? (Keycloak OIDC + OPA policy-as-code)
- How do you detect threats? (Falco monitors kernel-level events in containers)

**Scalability:**
- How does it handle more intersections? (Kafka partitioning + K3s HPA scales pods 2-10)
- How does it handle data growth? (90-day retention policy, edge aggregation reduces volume)

### Step 10.3 — Final Checklist Before Exam

- [ ] GitHub repo is public and has clean README
- [ ] All diagrams are in the diagrams/ folder
- [ ] Docker Compose starts all services successfully
- [ ] Sensor simulator generates data with visible anomalies
- [ ] AI inference detects anomalies with <50ms latency
- [ ] Grafana dashboard shows live data
- [ ] Prometheus has working alert rules
- [ ] Keycloak has 4 RBAC roles configured
- [ ] Unit tests all pass (7/7)
- [ ] Presentation slides are ready (10 slides)
- [ ] You can explain every component without reading notes
- [ ] You can modify the architecture live if asked

---

## TROUBLESHOOTING GUIDE

### Docker Issues

**"port already in use"**
```bash
# Find what's using the port
# Linux/Mac:
lsof -i :3000
# Windows:
netstat -ano | findstr :3000

# Kill the process, then retry docker compose up
```

**"docker compose" command not found**
```bash
# Try the older syntax:
docker-compose up -d

# Or install compose plugin:
sudo apt install docker-compose-plugin
```

### Kafka Issues

**"broker not available"**
```bash
# Wait 30 seconds for Kafka to fully start
# Check logs:
docker logs kafka

# Restart if needed:
docker compose restart kafka
```

### Python Issues

**"ModuleNotFoundError"**
```bash
# Make sure venv is activated:
source venv/bin/activate

# Reinstall:
pip install -r requirements.txt
```

**"Connection refused" on MQTT**
```bash
# The simulator falls back to stdout-only mode if MQTT is unavailable
# Make sure Mosquitto is running:
docker compose ps mosquitto
```

### AWS Issues

**"terraform plan" shows errors**
```bash
# Verify AWS credentials:
aws sts get-caller-identity

# If expired, reconfigure:
aws configure
```

### Stopping Everything

```bash
# Stop all Docker services
cd ~/smart-city-aiops/infrastructure/docker
docker compose down

# Stop Python processes
# Press Ctrl+C in each terminal

# Destroy AWS resources (important to avoid charges!)
cd ~/smart-city-aiops/infrastructure/terraform
terraform destroy
```

---

## QUICK REFERENCE COMMANDS

```bash
# Start everything locally
cd infrastructure/docker && docker compose up -d
python edge/sensor_simulator.py &
python edge/ai_inference.py &
python data-pipeline/stream_processor.py &

# Run tests
python -m pytest tests/ -v

# Check service health
docker compose ps
curl http://localhost:8000/metrics
curl http://localhost:9090/-/healthy
curl http://localhost:3000/api/health

# View logs
docker compose logs -f grafana
docker compose logs -f kafka
docker compose logs -f prometheus
```

---

**You're all set! Follow these phases in order over Days 1-3, then spend the rest of the 2 weeks practicing your demo and preparing for interview questions. Good luck with your exam, Ihsan!**
