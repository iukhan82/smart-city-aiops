# GDPR Compliance Documentation
## Smart City Edge AI & AIOps Platform

### 1. Data Processing Principles (Article 5)

| Principle | Implementation |
|-----------|---------------|
| Lawfulness | Processing based on legitimate interest (public safety) |
| Purpose Limitation | Data used only for traffic management and safety |
| Data Minimization | Edge aggregation — only statistical summaries sent to cloud |
| Accuracy | Real-time sensor validation and calibration checks |
| Storage Limitation | Auto-purge after 90 days (configurable) |
| Integrity & Confidentiality | TLS 1.3 encryption, Keycloak RBAC |

### 2. Data Categories Processed

| Data Type | Personal? | Edge/Cloud | Retention |
|-----------|-----------|------------|-----------|
| Vehicle counts | No | Both | 90 days |
| Pedestrian counts | No | Both | 90 days |
| Traffic speed | No | Both | 90 days |
| Weather data | No | Both | 90 days |
| Alert logs | No | Cloud | 1 year |
| Operator actions | Yes (name) | Cloud | 1 year |

### 3. Data Minimization at Edge

The platform enforces data minimization by:
- Processing raw sensor data locally on edge devices
- Sending only aggregated statistics (30-second windows) to cloud
- No camera images or video stored/transmitted
- No license plate data captured
- Pedestrian counts are anonymous aggregate numbers

### 4. Data Subject Rights

| Right | Implementation |
|-------|---------------|
| Right to Access (Art. 15) | API endpoint for data export |
| Right to Erasure (Art. 17) | Automated deletion via retention policies |
| Right to Restriction (Art. 18) | Per-intersection data processing toggle |
| Data Portability (Art. 20) | JSON/CSV export functionality |

### 5. Data Protection Impact Assessment (DPIA)

Risk assessment completed for all data processing activities:
- **Risk**: Re-identification from traffic patterns → **Mitigation**: k-anonymity on aggregated data
- **Risk**: Unauthorized access → **Mitigation**: Keycloak RBAC + OPA policies
- **Risk**: Data breach → **Mitigation**: Encryption at rest and in transit

### 6. Data Protection Officer

Contact: dpo@smartcity-platform.example.com
