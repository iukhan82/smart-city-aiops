#!/usr/bin/env python3
"""
Traffic Anomaly Detection Model Trainer
Trains an Isolation Forest model and exports to ONNX for edge deployment.
"""

import numpy as np
import joblib
import logging
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def generate_training_data(n_normal=5000, n_anomaly=250):
    """Generate synthetic traffic training data."""
    np.random.seed(42)
    
    # Normal traffic patterns
    normal = np.column_stack([
        np.random.normal(15, 5, n_normal),      # vehicle_count
        np.random.normal(8, 3, n_normal),        # pedestrian_count
        np.random.normal(45, 10, n_normal),      # avg_speed_kmh
        np.random.normal(40, 15, n_normal),      # occupancy_pct
        np.random.normal(22, 5, n_normal),       # temperature_c
        np.random.normal(55, 15, n_normal),      # humidity_pct
    ])
    
    # Anomalous traffic patterns
    anomalies = np.column_stack([
        np.random.normal(60, 15, n_anomaly),     # high vehicle count
        np.random.normal(35, 10, n_anomaly),     # high pedestrian count
        np.random.normal(10, 5, n_anomaly),      # low speed (congestion)
        np.random.normal(90, 8, n_anomaly),      # high occupancy
        np.random.normal(22, 5, n_anomaly),      # temperature (normal)
        np.random.normal(55, 15, n_anomaly),     # humidity (normal)
    ])
    
    return normal, anomalies


def train_model():
    """Train Isolation Forest anomaly detector."""
    logger.info("Generating training data...")
    normal_data, anomaly_data = generate_training_data()
    
    # Train on normal data only (unsupervised anomaly detection)
    scaler = StandardScaler()
    X_train = scaler.fit_transform(normal_data)
    
    logger.info("Training Isolation Forest model...")
    model = IsolationForest(
        n_estimators=100,
        contamination=0.05,
        max_features=6,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train)
    
    # Evaluate
    normal_preds = model.predict(scaler.transform(normal_data))
    anomaly_preds = model.predict(scaler.transform(anomaly_data))
    
    normal_accuracy = (normal_preds == 1).mean()
    anomaly_detection = (anomaly_preds == -1).mean()
    
    logger.info(f"Normal accuracy: {normal_accuracy:.2%}")
    logger.info(f"Anomaly detection rate: {anomaly_detection:.2%}")
    
    # Save model
    joblib.dump(model, "ai-models/anomaly_detector/isolation_forest.joblib")
    joblib.dump(scaler, "ai-models/anomaly_detector/scaler.joblib")
    logger.info("Model saved to ai-models/anomaly_detector/")
    
    # Export to ONNX
    try:
        from skl2onnx import convert_sklearn
        from skl2onnx.common.data_types import FloatTensorType
        
        initial_type = [("float_input", FloatTensorType([None, 6]))]
        onnx_model = convert_sklearn(model, initial_types=initial_type)
        
        with open("ai-models/anomaly_detector/model.onnx", "wb") as f:
            f.write(onnx_model.SerializeToString())
        logger.info("ONNX model exported to ai-models/anomaly_detector/model.onnx")
    except ImportError:
        logger.warning("skl2onnx not installed, skipping ONNX export")
    
    return model, scaler


if __name__ == "__main__":
    train_model()
