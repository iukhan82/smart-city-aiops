# Deployment Guide

## Local Development

```bash
# 1. Start all services
cd infrastructure/docker
docker-compose up -d

# 2. Create Kafka topics
bash data-pipeline/kafka/create-topics.sh

# 3. Start edge simulator
python edge/sensor_simulator.py &

# 4. Start AI inference
python edge/ai_inference.py &

# 5. Start stream processor
python data-pipeline/stream_processor.py &

# 6. Access Grafana at http://localhost:3000
```

## AWS Deployment

```bash
# 1. Configure AWS credentials
aws configure

# 2. Deploy infrastructure
cd infrastructure/terraform
terraform init
terraform plan
terraform apply

# 3. SSH into edge server
ssh -i smartcity-key.pem ubuntu@<PUBLIC_IP>

# 4. Start services on EC2
cd smart-city-aiops/infrastructure/docker
docker compose up -d
```

## K3s Deployment

```bash
# 1. Install K3s
curl -sfL https://get.k3s.io | sh -

# 2. Apply manifests
kubectl apply -f infrastructure/k3s/namespace.yml
kubectl apply -f infrastructure/k3s/edge-inference-deployment.yml
kubectl apply -f infrastructure/k3s/hpa.yml

# 3. Verify
kubectl get pods -n smartcity
```
