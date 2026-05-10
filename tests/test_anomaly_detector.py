"""Unit tests for the Traffic Anomaly Detector."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from edge.ai_inference import TrafficAnomalyDetector


def test_normal_traffic():
    detector = TrafficAnomalyDetector()
    data = {
        "vehicle_count": 10,
        "pedestrian_count": 5,
        "avg_speed_kmh": 45.0,
        "occupancy_pct": 30.0,
        "weather": {"temperature_c": 22, "humidity_pct": 55},
    }
    is_anomaly, score = detector.predict(data)
    assert not is_anomaly, "Normal traffic should not be flagged as anomaly"


def test_congestion_detected():
    detector = TrafficAnomalyDetector()
    data = {
        "vehicle_count": 65,
        "pedestrian_count": 5,
        "avg_speed_kmh": 3.0,
        "occupancy_pct": 95.0,
        "weather": {"temperature_c": 22, "humidity_pct": 55},
    }
    is_anomaly, score = detector.predict(data)
    assert is_anomaly, "Heavy congestion should be detected as anomaly"


def test_pedestrian_surge_detected():
    detector = TrafficAnomalyDetector()
    data = {
        "vehicle_count": 10,
        "pedestrian_count": 45,
        "avg_speed_kmh": 40.0,
        "occupancy_pct": 30.0,
        "weather": {"temperature_c": 22, "humidity_pct": 55},
    }
    is_anomaly, score = detector.predict(data)
    assert is_anomaly, "Pedestrian surge should be detected"


def test_feature_extraction():
    detector = TrafficAnomalyDetector()
    data = {
        "vehicle_count": 15,
        "pedestrian_count": 8,
        "avg_speed_kmh": 45.0,
        "occupancy_pct": 40.0,
        "weather": {"temperature_c": 22, "humidity_pct": 55},
    }
    features = detector.extract_features(data)
    assert features.shape == (1, 6), "Feature vector should have 6 dimensions"
