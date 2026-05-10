#!/usr/bin/env python3
"""
Edge AI Inference Engine
Runs anomaly detection model on incoming traffic sensor data.
Optimized for low-latency inference on edge devices using ONNX Runtime.
"""

import json
import time
import logging
import numpy as np
import paho.mqtt.client as mqtt
from datetime import datetime

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# Try ONNX Runtime, fall back to sklearn
try:
    import onnxruntime as ort
    USE_ONNX = True
    logger.info("Using ONNX Runtime for inference")
except ImportError:
    USE_ONNX = False
    logger.info("ONNX Runtime not available, using sklearn fallback")

from prometheus_client import Counter, Histogram, Gauge, start_http_server

# Prometheus metrics
INFERENCE_COUNT = Counter("edge_inference_total", "Total inference requests", ["intersection"])
INFERENCE_LATENCY = Histogram("edge_inference_latency_seconds", "Inference latency", ["intersection"])
ANOMALY_COUNT = Counter("edge_anomaly_detected_total", "Anomalies detected", ["intersection", "type"])
VEHICLE_GAUGE = Gauge("edge_vehicle_count", "Current vehicle count", ["intersection"])
PEDESTRIAN_GAUGE = Gauge("edge_pedestrian_count", "Current pedestrian count", ["intersection"])

# MQTT Configuration
MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_TOPIC = "smartcity/traffic/#"
MQTT_ALERT_TOPIC = "smartcity/alerts"


class TrafficAnomalyDetector:
    """Lightweight anomaly detector for edge deployment."""
    
    def __init__(self, model_path=None):
        self.model = None
        self.threshold_vehicle = 50      # vehicles per 5s window
        self.threshold_pedestrian = 30   # pedestrians per 5s window
        self.threshold_speed_low = 5.0   # km/h (potential congestion)
        self.threshold_occupancy = 85.0  # percent
        
        if model_path and USE_ONNX:
            try:
                self.model = ort.InferenceSession(model_path)
                logger.info(f"Loaded ONNX model from {model_path}")
            except Exception as e:
                logger.warning(f"Could not load ONNX model: {e}, using rule-based detection")
    
    def extract_features(self, data):
        """Extract feature vector from sensor data."""
        return np.array([[
            data.get("vehicle_count", 0),
            data.get("pedestrian_count", 0),
            data.get("avg_speed_kmh", 0),
            data.get("occupancy_pct", 0),
            data.get("weather", {}).get("temperature_c", 22),
            data.get("weather", {}).get("humidity_pct", 55),
        ]], dtype=np.float32)
    
    def predict(self, data):
        """Run anomaly detection inference."""
        features = self.extract_features(data)
        
        if self.model:
            input_name = self.model.get_inputs()[0].name
            result = self.model.run(None, {input_name: features})
            is_anomaly = int(result[0][0]) == -1  # Isolation Forest: -1 = anomaly
            score = float(result[1][0][0]) if len(result) > 1 else 0.0
        else:
            # Rule-based fallback
            is_anomaly = False
            anomaly_reasons = []
            
            if data.get("vehicle_count", 0) > self.threshold_vehicle:
                is_anomaly = True
                anomaly_reasons.append("high_vehicle_count")
            if data.get("pedestrian_count", 0) > self.threshold_pedestrian:
                is_anomaly = True
                anomaly_reasons.append("high_pedestrian_count")
            if data.get("avg_speed_kmh", 50) < self.threshold_speed_low and data.get("vehicle_count", 0) > 10:
                is_anomaly = True
                anomaly_reasons.append("possible_congestion")
            if data.get("occupancy_pct", 0) > self.threshold_occupancy:
                is_anomaly = True
                anomaly_reasons.append("high_occupancy")
            
            score = len(anomaly_reasons) / 4.0
            data["anomaly_reasons"] = anomaly_reasons
        
        return is_anomaly, score


def on_message(client, userdata, msg):
    """Process incoming MQTT sensor data."""
    detector = userdata["detector"]
    
    try:
        data = json.loads(msg.payload.decode())
        intersection_id = data.get("intersection_id", "unknown")
        
        # Track metrics
        VEHICLE_GAUGE.labels(intersection=intersection_id).set(data.get("vehicle_count", 0))
        PEDESTRIAN_GAUGE.labels(intersection=intersection_id).set(data.get("pedestrian_count", 0))
        
        # Run inference with timing
        start_time = time.time()
        is_anomaly, score = detector.predict(data)
        latency = time.time() - start_time
        
        INFERENCE_COUNT.labels(intersection=intersection_id).inc()
        INFERENCE_LATENCY.labels(intersection=intersection_id).observe(latency)
        
        if is_anomaly:
            anomaly_type = data.get("anomaly_type", "rule_based")
            ANOMALY_COUNT.labels(intersection=intersection_id, type=anomaly_type).inc()
            
            alert = {
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "intersection_id": intersection_id,
                "alert_type": "traffic_anomaly",
                "severity": "high" if score > 0.7 else "medium",
                "score": round(score, 3),
                "details": data,
                "recommended_action": determine_action(data),
            }
            
            client.publish(MQTT_ALERT_TOPIC, json.dumps(alert), qos=1)
            logger.warning(
                f"ANOMALY DETECTED at {intersection_id} | score={score:.3f} | "
                f"latency={latency*1000:.1f}ms | action={alert['recommended_action']}"
            )
        else:
            logger.debug(f"Normal at {intersection_id} | latency={latency*1000:.1f}ms")
    
    except Exception as e:
        logger.error(f"Error processing message: {e}")


def determine_action(data):
    """Determine automated response action based on anomaly type."""
    vehicle_count = data.get("vehicle_count", 0)
    pedestrian_count = data.get("pedestrian_count", 0)
    speed = data.get("avg_speed_kmh", 50)
    
    if speed < 5 and vehicle_count > 30:
        return "extend_green_phase"
    elif pedestrian_count > 30:
        return "activate_pedestrian_priority"
    elif vehicle_count > 50:
        return "reroute_traffic"
    else:
        return "notify_operator"


def main():
    # Start Prometheus metrics server
    start_http_server(8000)
    logger.info("Prometheus metrics available at :8000/metrics")
    
    detector = TrafficAnomalyDetector(model_path="ai-models/anomaly_detector/model.onnx")
    
    client = mqtt.Client(client_id="edge-ai-inference", userdata={"detector": detector})
    client.on_message = on_message
    
    try:
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        client.subscribe(MQTT_TOPIC, qos=1)
        logger.info("Edge AI Inference Engine started, listening for sensor data...")
        client.loop_forever()
    except ConnectionRefusedError:
        logger.error("Cannot connect to MQTT broker. Start the broker first.")
        logger.info("Running in standalone demo mode...")
        
        # Demo mode: generate and process sample data
        import sys
        sys.path.insert(0, ".")
        while True:
            sample = {
                "intersection_id": "INT-001",
                "vehicle_count": np.random.randint(5, 60),
                "pedestrian_count": np.random.randint(0, 40),
                "avg_speed_kmh": np.random.uniform(0, 80),
                "occupancy_pct": np.random.uniform(10, 100),
                "weather": {"temperature_c": 22, "humidity_pct": 55},
            }
            is_anomaly, score = detector.predict(sample)
            status = "ANOMALY" if is_anomaly else "NORMAL"
            logger.info(f"[DEMO] {status} | vehicles={sample['vehicle_count']} score={score:.3f}")
            time.sleep(2)


if __name__ == "__main__":
    main()
