#!/usr/bin/env python3
"""
Self-Healing Orchestrator
Monitors system health and automatically recovers failed components.
"""

import logging
import subprocess
import time
from datetime import datetime

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


class SelfHealingOrchestrator:
    """Monitors and auto-recovers infrastructure components."""
    
    SERVICES = {
        "mqtt-broker": {"check": "mosquitto", "restart_cmd": "docker restart mosquitto"},
        "kafka": {"check": "kafka", "restart_cmd": "docker restart kafka"},
        "prometheus": {"check": "prometheus", "restart_cmd": "docker restart prometheus"},
        "grafana": {"check": "grafana", "restart_cmd": "docker restart grafana"},
        "edge-inference": {"check": "ai_inference", "restart_cmd": "docker restart edge-inference"},
    }
    
    def __init__(self):
        self.restart_count = {}
        self.MAX_RESTARTS = 3
        self.RESTART_COOLDOWN = 300  # seconds
    
    def check_service_health(self, service_name, config):
        """Check if a service is running."""
        try:
            result = subprocess.run(
                ["docker", "ps", "--filter", f"name={config['check']}", "--format", "{{.Status}}"],
                capture_output=True, text=True, timeout=10
            )
            return "Up" in result.stdout
        except Exception:
            return False
    
    def attempt_recovery(self, service_name, config):
        """Attempt to restart a failed service."""
        key = service_name
        restarts = self.restart_count.get(key, {"count": 0, "last": 0})
        
        if restarts["count"] >= self.MAX_RESTARTS:
            if time.time() - restarts["last"] < self.RESTART_COOLDOWN:
                logger.error(f"Service {service_name} exceeded max restarts, escalating to operator")
                return False
            restarts["count"] = 0
        
        logger.warning(f"Attempting recovery of {service_name}...")
        try:
            subprocess.run(config["restart_cmd"].split(), timeout=30)
            restarts["count"] += 1
            restarts["last"] = time.time()
            self.restart_count[key] = restarts
            logger.info(f"Service {service_name} restarted successfully (attempt {restarts['count']})")
            return True
        except Exception as e:
            logger.error(f"Failed to restart {service_name}: {e}")
            return False
    
    def run(self):
        """Main health check loop."""
        logger.info("Self-healing orchestrator started")
        while True:
            for name, config in self.SERVICES.items():
                healthy = self.check_service_health(name, config)
                if not healthy:
                    logger.warning(f"Service {name} is DOWN")
                    self.attempt_recovery(name, config)
            time.sleep(30)


if __name__ == "__main__":
    orchestrator = SelfHealingOrchestrator()
    orchestrator.run()
