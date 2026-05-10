#!/usr/bin/env python3
"""
AIOps Automated Anomaly Response Engine
Receives anomaly alerts and triggers automated remediation actions.
"""

import json
import logging
import time
from datetime import datetime

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


class AnomalyResponseEngine:
    """Automated response engine for traffic anomalies."""
    
    RESPONSE_PLAYBOOKS = {
        "congestion": [
            {"action": "extend_green_phase", "duration_sec": 30, "priority": "high"},
            {"action": "activate_alternate_routes", "priority": "medium"},
            {"action": "notify_traffic_control_center", "priority": "low"},
        ],
        "accident": [
            {"action": "alert_emergency_services", "priority": "critical"},
            {"action": "activate_detour_signage", "priority": "high"},
            {"action": "reduce_speed_limit", "value": 30, "priority": "high"},
            {"action": "notify_traffic_control_center", "priority": "medium"},
        ],
        "pedestrian_surge": [
            {"action": "activate_pedestrian_priority", "priority": "high"},
            {"action": "extend_walk_signal", "duration_sec": 15, "priority": "high"},
            {"action": "reduce_vehicle_speed_limit", "value": 20, "priority": "medium"},
        ],
        "high_occupancy": [
            {"action": "divert_incoming_traffic", "priority": "high"},
            {"action": "open_overflow_lanes", "priority": "medium"},
        ],
    }
    
    def __init__(self):
        self.action_log = []
    
    def handle_anomaly(self, alert):
        """Process an anomaly alert and execute response playbook."""
        anomaly_type = alert.get("details", {}).get("anomaly_type", "unknown")
        intersection_id = alert.get("intersection_id", "unknown")
        severity = alert.get("severity", "medium")
        
        playbook = self.RESPONSE_PLAYBOOKS.get(anomaly_type, [
            {"action": "notify_operator", "priority": "medium"}
        ])
        
        logger.info(f"Executing playbook for {anomaly_type} at {intersection_id} (severity: {severity})")
        
        results = []
        for step in playbook:
            result = self._execute_action(intersection_id, step)
            results.append(result)
            self.action_log.append(result)
        
        return {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "intersection_id": intersection_id,
            "anomaly_type": anomaly_type,
            "actions_taken": results,
            "status": "completed",
        }
    
    def _execute_action(self, intersection_id, action):
        """Execute a single remediation action."""
        action_name = action["action"]
        
        logger.info(f"  -> Executing: {action_name} (priority: {action['priority']})")
        
        # In production, these would call actual traffic control APIs
        result = {
            "action": action_name,
            "intersection_id": intersection_id,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "status": "executed",
            "priority": action["priority"],
        }
        
        # Simulate execution
        time.sleep(0.1)
        
        return result
    
    def get_action_history(self, limit=50):
        """Return recent action history."""
        return self.action_log[-limit:]


if __name__ == "__main__":
    engine = AnomalyResponseEngine()
    
    # Test with sample alert
    sample_alert = {
        "intersection_id": "INT-001",
        "severity": "high",
        "score": 0.85,
        "details": {
            "anomaly_type": "congestion",
            "vehicle_count": 65,
            "avg_speed_kmh": 3.2,
            "occupancy_pct": 95.0,
        }
    }
    
    result = engine.handle_anomaly(sample_alert)
    print(json.dumps(result, indent=2))
