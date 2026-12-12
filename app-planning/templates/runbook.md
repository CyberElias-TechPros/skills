# Runbook — <service or procedure>

**Owner:** <name> · **Last rehearsed:** <date> · **Review:** <date>

## When to use this
<The symptom, in the words an alert or a user would use.>

## First five minutes
1. Confirm the symptom: <command or dashboard link>
2. Check scope: is it one user, one tenant, or everyone?
3. Declare severity: SEV-<n>, and name the incident commander
4. Post in <channel> with the template below
5. Do not debug alone past ten minutes — escalate

## Diagnosis
| Check | Where | Expected | If not |
| --- | --- | --- | --- |
|  |  |  |  |

## Recovery
| Scenario | Action | Risk | Reversible |
| --- | --- | --- | --- |
|  | rollback deploy |  | yes |
|  | fail over |  |  |
|  | disable feature flag |  |  |
|  | restore backup |  | no — data loss after restore point |

## Communication
- **Users:** <status page template>
- **Regulator:** <if notification duties apply — who, within what deadline>
- **Partners/vendors:** <template>

## After
- [ ] Timeline captured with timestamps
- [ ] Postmortem scheduled within 48 hours
- [ ] One owned, dated action
- [ ] Runbook updated with what was missing
