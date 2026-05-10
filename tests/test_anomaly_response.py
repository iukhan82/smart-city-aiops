"""Unit tests for the AIOps Anomaly Response Engine."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aiops.anomaly_response import AnomalyResponseEngine


def test_congestion_playbook():
    engine = AnomalyResponseEngine()
    alert = {
        "intersection_id": "INT-001",
        "severity": "high",
        "score": 0.85,
        "details": {"anomaly_type": "congestion"},
    }
    result = engine.handle_anomaly(alert)
    assert result["status"] == "completed"
    assert len(result["actions_taken"]) == 3


def test_accident_playbook():
    engine = AnomalyResponseEngine()
    alert = {
        "intersection_id": "INT-002",
        "severity": "critical",
        "details": {"anomaly_type": "accident"},
    }
    result = engine.handle_anomaly(alert)
    assert result["status"] == "completed"
    assert len(result["actions_taken"]) == 4


def test_unknown_anomaly_fallback():
    engine = AnomalyResponseEngine()
    alert = {
        "intersection_id": "INT-003",
        "severity": "low",
        "details": {"anomaly_type": "unknown_type"},
    }
    result = engine.handle_anomaly(alert)
    assert result["status"] == "completed"
    assert result["actions_taken"][0]["action"] == "notify_operator"
