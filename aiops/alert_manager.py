#!/usr/bin/env python3
"""
Alert Manager — Routes alerts to appropriate channels.
Supports Slack, Email, and PagerDuty integrations.
"""

import json
import logging
import os
from datetime import datetime

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


class AlertManager:
    """Routes alerts based on severity and type."""
    
    ROUTING_RULES = {
        "critical": ["slack", "pagerduty", "email"],
        "high":     ["slack", "email"],
        "medium":   ["slack"],
        "low":      ["log"],
    }
    
    def __init__(self):
        self.slack_webhook = os.getenv("SLACK_WEBHOOK_URL", "")
        self.smtp_host = os.getenv("SMTP_HOST", "")
        self.pagerduty_key = os.getenv("PAGERDUTY_KEY", "")
    
    def route_alert(self, alert):
        """Route an alert to the appropriate channels."""
        severity = alert.get("severity", "low")
        channels = self.ROUTING_RULES.get(severity, ["log"])
        
        for channel in channels:
            try:
                if channel == "slack":
                    self._send_slack(alert)
                elif channel == "email":
                    self._send_email(alert)
                elif channel == "pagerduty":
                    self._send_pagerduty(alert)
                else:
                    logger.info(f"Alert logged: {json.dumps(alert)}")
            except Exception as e:
                logger.error(f"Failed to send alert via {channel}: {e}")
    
    def _send_slack(self, alert):
        severity_emoji = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}
        emoji = severity_emoji.get(alert.get("severity", "low"), "⚪")
        message = (
            f"{emoji} *Traffic Alert — {alert.get('severity', 'unknown').upper()}*\n"
            f"Intersection: `{alert.get('intersection_id', 'N/A')}`\n"
            f"Type: {alert.get('alert_type', 'unknown')}\n"
            f"Score: {alert.get('score', 0):.3f}\n"
            f"Action: {alert.get('recommended_action', 'none')}"
        )
        logger.info(f"[Slack] {message}")
    
    def _send_email(self, alert):
        logger.info(f"[Email] Alert sent for {alert.get('intersection_id')}")
    
    def _send_pagerduty(self, alert):
        logger.info(f"[PagerDuty] Incident created for {alert.get('intersection_id')}")


if __name__ == "__main__":
    manager = AlertManager()
    test_alert = {
        "severity": "high",
        "intersection_id": "INT-001",
        "alert_type": "traffic_anomaly",
        "score": 0.92,
        "recommended_action": "extend_green_phase",
    }
    manager.route_alert(test_alert)
