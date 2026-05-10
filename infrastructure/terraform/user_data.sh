#!/bin/bash
# EC2 Bootstrap Script for Smart City Edge Server

set -e

# Update system
apt-get update && apt-get upgrade -y

# Install Docker
curl -fsSL https://get.docker.com | sh
usermod -aG docker ubuntu

# Install Docker Compose
apt-get install -y docker-compose-plugin

# Install K3s (Lightweight Kubernetes)
curl -sfL https://get.k3s.io | sh -

# Install Python dependencies
apt-get install -y python3-pip python3-venv
pip3 install --break-system-packages paho-mqtt confluent-kafka prometheus-client onnxruntime

# Clone project
cd /home/ubuntu
git clone https://github.com/PLACEHOLDER/smart-city-aiops.git || true
cd smart-city-aiops

# Start services
cd infrastructure/docker
docker compose up -d

echo "Smart City Edge Server setup complete!"
