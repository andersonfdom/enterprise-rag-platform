# Kubernetes CrashLoopBackOff Runbook

## Symptoms
Pods restart repeatedly, readiness probes fail, and the deployment does not reach the desired replica count.

## Response
Inspect pod events, previous container logs, resource limits, configuration, and secret references. Roll back the deployment if the failure began immediately after a release.

## Recovery
Fix the startup error, deploy to a staging namespace, verify probes, and then promote the corrected image.
