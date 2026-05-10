#!/usr/bin/env python3
"""
Real-Time Stream Processor
Consumes traffic data from Kafka, applies analytics, and triggers AIOps workflows.
"""

import json
import logging
import time
from datetime import datetime
from collections import deque

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

try:
    from confluent_kafka import Consumer, KafkaError
    KAFKA_AVAILABLE = True
except ImportError:
    KAFKA_AVAILABLE = False
    logger.warning("Kafka not available, running in simulation mode")


class TrafficStreamProcessor:
    """Processes real-time traffic data streams."""
    
    def __init__(self):
        self.sliding_window = deque(maxlen=100)
        self.alert_cooldown = {}  # intersection_id -> last_alert_time
        self.COOLDOWN_SECONDS = 60
    
    def process_event(self, event):
        """Process a single traffic event."""
        self.sliding_window.append(event)
        intersection_id = event.get("intersection_id", "unknown")
        
        # Check for sustained anomalies
        recent = [e for e in self.sliding_window
                  if e.get("intersection_id") == intersection_id]
        
        if len(recent) >= 3:
            anomaly_rate = sum(1 for e in recent[-5:] if e.get("anomalies_in_window", 0) > 0) / min(5, len(recent))
            
            if anomaly_rate > 0.5:
                self._trigger_aiops_action(intersection_id, anomaly_rate, recent[-1])
        
        return event
    
    def _trigger_aiops_action(self, intersection_id, anomaly_rate, latest_data):
        """Trigger automated AIOps response."""
        now = time.time()
        last_alert = self.alert_cooldown.get(intersection_id, 0)
        
        if now - last_alert < self.COOLDOWN_SECONDS:
            return  # Still in cooldown
        
        self.alert_cooldown[intersection_id] = now
        
        action = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "intersection_id": intersection_id,
            "anomaly_rate": round(anomaly_rate, 2),
            "action": "auto_remediation",
            "details": {
                "avg_vehicles": latest_data.get("avg_vehicle_count", 0),
                "avg_speed": latest_data.get("avg_speed_kmh", 0),
            }
        }
        
        logger.warning(f"AIOps ACTION triggered for {intersection_id}: {json.dumps(action)}")
        return action


def main():
    processor = TrafficStreamProcessor()
    
    if KAFKA_AVAILABLE:
        consumer = Consumer({
            "bootstrap.servers": "localhost:9092",
            "group.id": "stream-processor",
            "auto.offset.reset": "latest",
        })
        consumer.subscribe(["smartcity.traffic.events", "smartcity.traffic.alerts"])
        
        logger.info("Stream processor started, consuming from Kafka...")
        
        while True:
            msg = consumer.poll(1.0)
            if msg is None:
                continue
            if msg.error():
                if msg.error().code() != KafkaError._PARTITION_EOF:
                    logger.error(f"Kafka error: {msg.error()}")
                continue
            
            event = json.loads(msg.value().decode())
            processor.process_event(event)
    else:
        logger.info("Running in simulation mode (no Kafka)")
        import numpy as np
        while True:
            sim_event = {
                "intersection_id": f"INT-{np.random.choice(['001','002','003'])}",
                "avg_vehicle_count": np.random.randint(5, 60),
                "avg_speed_kmh": np.random.uniform(5, 80),
                "anomalies_in_window": np.random.choice([0, 0, 0, 1], p=[0.7, 0.1, 0.1, 0.1]),
            }
            processor.process_event(sim_event)
            time.sleep(2)


if __name__ == "__main__":
    main()
