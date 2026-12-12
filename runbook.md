# Runbook — Cost Anomaly Alerts

## What the alert means
A service's daily cost exceeded 1.5× its 7-day rolling-median baseline, with an absolute overspend of at least $10. This is a *signal* to investigate, not a *verdict*. 

## Triage steps
1. **Confirm scope** — is it one service, or several? One day, or sustained?
   - *Single day, single service* → likely a deployment, batch job, or one-off.
   - *Multiple services, same day* → look for shared infrastructure cause (data transfer, autoscaling event).
2. **Check recent changes** — deploys, config changes, or scaling policy changes in the last 24–48 hours.
3. **Check usage drivers** — did request volume or data egress spike proportionally? If so, the cost is legitimate.
4. **Check for waste** — unattached volumes, idle instances, orphaned resources, `UnusedReservation`.
5. **Assign owner** — route findings to the service team with cost, expected, and overspend data.

## Escalation
- Overspend > $500 in a day, or sustained over 3 days.
- Anomaly in a service with no obvious usage growth (possible misconfiguration or leak).

## After Resolution
- Record the cause and fix in the incident log.
- If the baseline was wrong (legitimate growth), adjust or accept the new baseline.