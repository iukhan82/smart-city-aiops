# ISO 27001:2022 Controls Mapping
## Smart City Edge AI & AIOps Platform

### Annex A Controls Implementation

| Control | Title | Implementation | Status |
|---------|-------|---------------|--------|
| A.5.1 | Policies for information security | Security policy documented in /security/ | Implemented |
| A.5.2 | Information security roles | Keycloak RBAC with 4 defined roles | Implemented |
| A.6.1 | Screening | N/A (academic project) | N/A |
| A.7.1 | Physical security perimeters | Edge devices in secure enclosures | Planned |
| A.8.1 | User endpoint devices | Edge devices hardened with minimal OS | Implemented |
| A.8.2 | Privileged access rights | OPA policy enforcement for admin actions | Implemented |
| A.8.3 | Information access restriction | RBAC via Keycloak + OPA | Implemented |
| A.8.5 | Secure authentication | Keycloak OIDC with MFA support | Implemented |
| A.8.9 | Configuration management | Terraform IaC + GitOps | Implemented |
| A.8.15 | Logging | OpenTelemetry + Prometheus + Grafana | Implemented |
| A.8.16 | Monitoring activities | Prometheus alerts + Falco runtime | Implemented |
| A.8.20 | Networks security | TLS 1.3 + mTLS between services | Implemented |
| A.8.24 | Use of cryptography | TLS 1.3, AES-256 at rest | Implemented |
| A.8.25 | Secure development lifecycle | GitHub Actions CI/CD with security scans | Implemented |
| A.8.28 | Secure coding | Trivy vulnerability scanning, SAST | Implemented |

### Risk Assessment Summary

| Risk | Likelihood | Impact | Treatment |
|------|-----------|--------|-----------|
| Data breach via edge device | Medium | High | Encryption + network segmentation |
| Unauthorized access to dashboards | Low | Medium | Keycloak RBAC + OPA |
| Service disruption | Medium | High | Self-healing + auto-scaling |
| Model poisoning | Low | High | Model versioning + validation |
| Insider threat | Low | Medium | Audit logging + Falco monitoring |

### Continuous Improvement

- Monthly security reviews
- Quarterly penetration testing
- Annual risk assessment update
- Incident response drills every 6 months
