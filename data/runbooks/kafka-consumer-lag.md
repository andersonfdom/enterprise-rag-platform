# Kafka Consumer Lag Runbook

## Symptoms
Consumer group lag grows, event processing falls behind, and downstream dashboards show stale records.

## Response
Check broker health, partition assignment, consumer errors, and processing time. Scale consumers only when partitions are available and the bottleneck is CPU or downstream latency.

## Recovery
Replay poison messages from the dead-letter topic after fixing the schema or handler. Monitor lag until it returns to the normal range.
