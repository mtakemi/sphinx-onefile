# Operations

## Daily tasks

1. Check the error rate on the monitoring dashboard
2. Check whether the backup jobs succeeded
3. If there is a problem, restart by following the steps in [Setup](setup.md) (for the settings, see {ref}`config-file`)[^1]

[^1]: The person on duty decides whether to restart.

:::{tip}
If the error rate exceeds 1%, escalate to the person on call.
:::

## Incident response

### Initial triage

| Symptom | Where to check | Action |
| --- | --- | --- |
| The screen does not appear | Web front end logs | Redeploy |
| The API times out | CPU usage of the API server | Scale out |
| Data is inconsistent | Database replication lag | Contact the DBA |

### Escalation

:::{danger}
Recovery work that involves deleting data must always be done by two people.
:::

## Regular maintenance

### Monthly

- Apply OS patches
- Check certificate expiration dates

### Yearly

- Disaster recovery drill
- Review of access rights
