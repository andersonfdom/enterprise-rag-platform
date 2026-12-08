# Database Failover Runbook

## Symptoms
Primary database health checks fail, write latency rises sharply, and application errors mention connection timeouts.

## Response
Confirm the outage in monitoring, stop nonessential batch jobs, promote the synchronous replica, and update the connection endpoint. Validate read and write probes before reopening traffic.

## Recovery
Rebuild the former primary as a replica, compare replication lag, and schedule a controlled failback during a maintenance window.
