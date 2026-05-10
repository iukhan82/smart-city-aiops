#!/usr/bin/env python3
"""
Edge Agent — MQTT to Kafka Bridge
Subscribes to MQTT topics and forwards processed data to Kafka for cloud processing.
Implements data filtering, batching, and edge-level aggregation.
"""

import json
import logging
import time
from datetime import datetime
from collections import defaultdict

import paho.mqtt.client as mqtt

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# Try Kafka, graceful fallback
try:
    from confluent_kafka import Producer
    KAFKA_AVAILABLE = True
except ImportError:
    KAFKA_AVAILABLE = False
    logger.warning("confluent_kafka not available, will log to stdout")

MQTT_BROKER = "localhost"
MQTT_PORT = 1883
KAFKA_BROKER = "localhost:9092"
KAFKA_TOPIC = "smartcity.traffic.events"
KAFKA_ALERTS_TOPIC = "smartcity.traffic.alerts"

# Aggregation buffer
agg_buffer = defaultdict(list)
AGG_WINDOW_SEC = 30


def create_kafka_producer():
    if not KAFKA_AVAILABLE:
        return None
    return Producer({
        "bootstrap.servers": KAFKA_BROKER,
        "client.id": "edge-agent",
        "acks": "all",
        "retries": 3,
        "compression.type": "snappy",
    })


def kafka_delivery_report(err, msg):
    if err:
        logger.error(f"Kafka delivery failed: {err}")
    else:
        logger.debug(f"Kafka message delivered to {msg.topic()} [{msg.partition()}]")


def aggregate_and_forward(producer):
    """Aggregate buffered data and send to Kafka (data minimization for GDPR)."""
    for intersection_id, readings in agg_buffer.items():
        if not readings:
            continue
        
        aggregated = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "intersection_id": intersection_id,
            "window_seconds": AGG_WINDOW_SEC,
            "sample_count": len(readings),
            "avg_vehicle_count": sum(r["vehicle_count"] for r in readings) / len(readings),
            "max_vehicle_count": max(r["vehicle_count"] for r in readings),
            "avg_pedestrian_count": sum(r["pedestrian_count"] for r in readings) / len(readings),
            "avg_speed_kmh": sum(r["avg_speed_kmh"] for r in readings) / len(readings),
            "avg_occupancy_pct": sum(r["occupancy_pct"] for r in readings) / len(readings),
            "anomalies_in_window": sum(1 for r in readings if r.get("is_anomaly")),
        }
        
        payload = json.dumps(aggregated).encode("utf-8")
        
        if producer:
            producer.produce(KAFKA_TOPIC, value=payload, key=intersection_id.encode(), callback=kafka_delivery_report)
            producer.flush()
        
        logger.info(f"Aggregated {len(readings)} readings for {intersection_id} -> Kafka")
    
    agg_buffer.clear()


def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload.decode())
        intersection_id = data.get("intersection_id", "unknown")
        
        # Buffer for aggregation
        agg_buffer[intersection_id].append(data)
        
        # Forward alerts immediately (no aggregation delay)
        if data.get("is_anomaly"):
            producer = userdata.get("producer")
            if producer:
                producer.produce(KAFKA_ALERTS_TOPIC, value=json.dumps(data).encode(), key=intersection_id.encode(), callback=kafka_delivery_report)
                producer.flush()
            logger.warning(f"Alert forwarded immediately for {intersection_id}")
    except Exception as e:
        logger.error(f"Error processing message: {e}")


def main():
    producer = create_kafka_producer()
    
    client = mqtt.Client(client_id="edge-agent", userdata={"producer": producer})
    client.on_message = on_message
    
    try:
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
    except ConnectionRefusedError:
        logger.error("MQTT broker unavailable. Exiting.")
        return
    
    client.subscribe("smartcity/traffic/#", qos=1)
    client.subscribe("smartcity/alerts", qos=1)
    client.loop_start()
    
    logger.info("Edge Agent started — bridging MQTT to Kafka")
    
    while True:
        time.sleep(AGG_WINDOW_SEC)
        aggregate_and_forward(producer)


if __name__ == "__main__":
    main()
