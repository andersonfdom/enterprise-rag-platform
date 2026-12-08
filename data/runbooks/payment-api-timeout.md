# Payment API Timeout Runbook

## Symptoms
Checkout requests time out, payment authorization latency increases, and duplicate charge concerns appear.

## Response
Check provider status, connection pools, DNS, TLS, and idempotency keys. Do not retry non-idempotent authorization requests blindly. Queue reconciliation for uncertain transactions.

## Recovery
Restore provider connectivity, reconcile pending authorizations, and communicate affected order status to support.
