#!/usr/bin/env python3
"""
Smart City IoT Traffic Sensor Simulator
Generates realistic traffic sensor data and publishes via MQTT.
Simulates: vehicle counts, pedestrian counts, speed, occupancy, weather.
"""

import json
import time
import random
import logging
from datetime import datetime
import paho.mqtt.client as mqtt

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# MQTT Configuration
MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_TOPIC_PREFIX = "smartcity/traffic"

# Intersection definitions
INTERSECTIONS = [
    {"id": "INT-001", "name": "Main St & 1st Ave",    "lat": 34.0522, "lon": -118.2437},
    {"id": "INT-002", "name": "Park Rd & Oak Blvd",   "lat": 34.0530, "lon": -118.2450},
    {"id": "INT-003", "name": "Highway 101 On-Ramp",  "lat": 34.0515, "lon": -118.2420},
    {"id": "INT-004", "name": "School Zone - Elm St",  "lat": 34.0540, "lon": -118.2465},
]

def get_time_factor():
    """Return a traffic multiplier based on time of day (simulates rush hours)."""
    hour = datetime.now().hour
    if 7 <= hour <= 9:    return 2.5   # Morning rush
    elif 11 <= hour <= 13: return 1.5  # Lunch
    elif 16 <= hour <= 19: return 3.0  # Evening rush
    elif 22 <= hour or hour <= 5: return 0.3  # Night
    else:                  return 1.0  # Normal

def generate_sensor_data(intersection):
    """Generate a single sensor reading for an intersection."""
    time_factor = get_time_factor()
    
    # Base values with time-of-day adjustment
    vehicle_count = max(0, int(random.gauss(15 * time_factor, 5)))
    pedestrian_count = max(0, int(random.gauss(8 * time_factor, 3)))
    avg_speed_kmh = max(0, random.gauss(45 / time_factor, 10))
    occupancy_pct = min(100, max(0, random.gauss(40 * time_factor, 15)))
    
    # Inject anomalies (5% chance)
    is_anomaly = random.random() < 0.05
    if is_anomaly:
        anomaly_type = random.choice(["congestion", "accident", "pedestrian_surge"])
        if anomaly_type == "congestion":
            vehicle_count *= 4
            avg_speed_kmh = max(0, avg_speed_kmh * 0.2)
            occupancy_pct = min(100, occupancy_pct * 2.5)
        elif anomaly_type == "accident":
            vehicle_count = max(0, vehicle_count - 10)
            avg_speed_kmh = 0
            occupancy_pct = 100
        elif anomaly_type == "pedestrian_surge":
            pedestrian_count *= 5
    
    return {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "intersection_id": intersection["id"],
        "intersection_name": intersection["name"],
        "location": {"lat": intersection["lat"], "lon": intersection["lon"]},
        "vehicle_count": vehicle_count,
        "pedestrian_count": pedestrian_count,
        "avg_speed_kmh": round(avg_speed_kmh, 1),
        "occupancy_pct": round(occupancy_pct, 1),
        "weather": {
            "temperature_c": round(random.gauss(22, 5), 1),
            "humidity_pct": round(random.gauss(55, 15), 1),
            "visibility_m": random.choice([1000, 5000, 10000]),
        },
        "signal_phase": random.choice(["green", "yellow", "red"]),
        "is_anomaly": is_anomaly,
        "anomaly_type": anomaly_type if is_anomaly else None,
    }


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        logger.info("Connected to MQTT Broker successfully")
    else:
        logger.error(f"Failed to connect to MQTT Broker, return code {rc}")


def main():
    client = mqtt.Client(client_id="traffic-sensor-sim")
    client.on_connect = on_connect
    
    try:
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        client.loop_start()
    except ConnectionRefusedError:
        logger.warning("MQTT broker not available, running in stdout-only mode")
        client = None
    
    logger.info(f"Starting traffic sensor simulator for {len(INTERSECTIONS)} intersections")
    
    while True:
        for intersection in INTERSECTIONS:
            data = generate_sensor_data(intersection)
            topic = f"{MQTT_TOPIC_PREFIX}/{intersection['id']}"
            payload = json.dumps(data)
            
            if client:
                client.publish(topic, payload, qos=1)
            
            logger.info(
                f"[{intersection['id']}] vehicles={data['vehicle_count']} "
                f"peds={data['pedestrian_count']} speed={data['avg_speed_kmh']}km/h "
                f"occupancy={data['occupancy_pct']}% "
                f"{'*** ANOMALY: ' + str(data['anomaly_type']) + ' ***' if data['is_anomaly'] else ''}"
            )
        
        time.sleep(5)  # 5-second interval between readings


if __name__ == "__main__":
    main()
