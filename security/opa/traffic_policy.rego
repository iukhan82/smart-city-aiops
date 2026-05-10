package smartcity.traffic

# Role-Based Access Control Policy for Smart City Platform
# Enforced via Open Policy Agent (OPA)

default allow = false

# City admins have full access
allow {
    input.user.role == "city-admin"
}

# Traffic operators can view and acknowledge alerts
allow {
    input.user.role == "traffic-operator"
    input.action == "view"
    input.resource.type == "traffic_data"
}

allow {
    input.user.role == "traffic-operator"
    input.action == "acknowledge"
    input.resource.type == "alert"
}

# Data analysts can only read analytics
allow {
    input.user.role == "data-analyst"
    input.action == "view"
    input.resource.type == "analytics"
}

# Security auditors can view logs and compliance reports
allow {
    input.user.role == "security-auditor"
    input.action == "view"
    input.resource.type == "audit_log"
}

allow {
    input.user.role == "security-auditor"
    input.action == "view"
    input.resource.type == "compliance_report"
}

# Deny access to PII data unless explicitly authorized
deny_pii {
    input.resource.contains_pii == true
    not input.user.gdpr_authorized == true
}

# Data retention policy check
data_retention_valid {
    input.data.age_days <= 90
}
