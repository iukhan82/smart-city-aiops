#!/bin/bash
# Create Kafka topics for Smart City platform

KAFKA_BROKER="localhost:9092"

echo "Creating Kafka topics..."

kafka-topics --create --bootstrap-server $KAFKA_BROKER \
  --topic smartcity.traffic.events \
  --partitions 4 --replication-factor 1 \
  --config retention.ms=604800000

kafka-topics --create --bootstrap-server $KAFKA_BROKER \
  --topic smartcity.traffic.alerts \
  --partitions 2 --replication-factor 1 \
  --config retention.ms=2592000000

kafka-topics --create --bootstrap-server $KAFKA_BROKER \
  --topic smartcity.traffic.aggregated \
  --partitions 4 --replication-factor 1

kafka-topics --create --bootstrap-server $KAFKA_BROKER \
  --topic smartcity.aiops.actions \
  --partitions 2 --replication-factor 1

echo "Topics created successfully!"
kafka-topics --list --bootstrap-server $KAFKA_BROKER
