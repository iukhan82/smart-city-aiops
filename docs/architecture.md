# System Architecture Documentation

## 1. Overview

The Smart City Edge AI & AIOps Platform consists of three main layers:

### Edge Layer
- IoT sensors at traffic intersections generate real-time data
- Edge devices run K3s (lightweight Kubernetes) with Docker containers
- AI inference happens locally using ONNX Runtime for sub-100ms latency
- MQTT (Mosquitto) handles device-to-edge communication
- OpenTelemetry agents collect metrics and traces

### Data Pipeline Layer
- Apache Kafka handles event streaming between edge and cloud
- Edge agents aggregate data in 30-second windows (GDPR data minimization)
- Alerts bypass aggregation for real-time incident response
- Stream processors apply rolling-window analytics

### Cloud/AIOps Layer
- Prometheus collects metrics from all components
- Grafana provides real-time dashboards
- AIOps engine detects sustained anomalies and triggers automated responses
- Keycloak manages identity and RBAC
- OPA enforces fine-grained access policies
- Falco monitors runtime security

## 2. Data Flow

1. Sensors → MQTT (Mosquitto) → Edge AI Inference (ONNX)
2. Edge AI → Anomaly Detection → Local Alert (if anomaly)
3. Edge Agent → Kafka (aggregated every 30s)
4. Kafka → Stream Processor → AIOps Engine
5. AIOps → Automated Response (signal timing, rerouting, alerts)

## 3. Security Architecture

- All communication encrypted with TLS 1.3
- Service-to-service authentication via mTLS
- Keycloak for user identity (OIDC)
- OPA for policy-as-code authorization
- Falco for runtime threat detection
- Trivy for container vulnerability scanning

## 4. Scalability

- K3s HPA scales edge inference pods (2-10 replicas)
- Kafka partitioning enables parallel processing
- Prometheus federation for multi-cluster monitoring
- Stateless edge services enable horizontal scaling
