# Deployment Rollback Runbook

## Symptoms
Error rate, latency, or failed health checks increase immediately after a production release.

## Response
Freeze further deployments, identify the last known good version, roll back application traffic, and verify database migration compatibility.

## Recovery
Open an incident review, add a regression test for the failure, and require canary analysis before the next release.
