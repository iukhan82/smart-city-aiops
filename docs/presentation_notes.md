# Presentation Notes (15-20 minutes)

## Slide 1: Title (30 sec)
"Edge AI & AIOps Platform for Real-Time Smart City Infrastructure"

## Slide 2: Problem Statement (1 min)
- Cities generate massive IoT data from traffic sensors
- Cloud-only processing causes latency (100ms+ round trip)
- Manual incident response is too slow for traffic emergencies
- Need: Real-time processing at the edge + automated response

## Slide 3: Solution Architecture (3 min)
- Show the 3-layer architecture diagram
- Explain edge → pipeline → cloud flow
- Emphasize: AI runs on edge for <50ms latency

## Slide 4: Edge Computing Implementation (3 min)
- K3s lightweight Kubernetes on edge devices
- Docker containers for each microservice
- MQTT for sensor data ingestion
- Demo: Show sensor simulator output

## Slide 5: AI at the Edge (3 min)
- Isolation Forest model for anomaly detection
- Trained on synthetic traffic data, exported to ONNX
- Feature vector: [vehicles, pedestrians, speed, occupancy, temp, humidity]
- Rule-based fallback for reliability
- Demo: Show anomaly detection in real-time

## Slide 6: AIOps & Automation (2 min)
- Prometheus + Grafana monitoring
- Automated response playbooks (congestion, accident, pedestrian surge)
- Self-healing: auto-restart failed services
- Alert routing by severity

## Slide 7: Security & Compliance (2 min)
- Keycloak RBAC (4 roles)
- OPA policy-as-code
- Falco runtime security
- GDPR: data minimization at edge
- ISO 27001: controls mapping

## Slide 8: Live Demo (3 min)
- Start sensor simulator
- Show Grafana dashboard
- Trigger an anomaly
- Show automated response

## Slide 9: Conclusion (1 min)
- Scalable, secure, compliant
- Edge reduces latency by 10x vs cloud-only
- AIOps reduces incident response from minutes to seconds
