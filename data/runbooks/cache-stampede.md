# Cache Stampede Runbook

## Symptoms
Cache hit ratio drops, database CPU spikes, and many identical requests rebuild the same expired key.

## Response
Enable request coalescing, add jitter to expiration times, serve stale content briefly, and protect the database with rate limits.

## Recovery
Warm critical keys gradually, review TTL policy, and add alerts for hit ratio and origin request volume.
