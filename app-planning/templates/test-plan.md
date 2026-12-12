# Test plan — <release>

**Owner:** <name> · **Scope:** <release> · **Exit criteria owner:** <name>

## 1. Risk-based scope
| Area | Risk if broken | Depth of testing | Method |
| --- | --- | --- | --- |
| Signup / login |  |  |  |
| Payment |  |  |  |
| Core action |  |  |  |
| Data export / deletion |  |  |  |
| Admin |  |  |  |

## 2. Levels
| Level | What it covers | Automated | Owner |
| --- | --- | --- | --- |
| Unit | logic, edge cases | yes |  |
| Integration | contracts, database, third parties | partial |  |
| End-to-end | six critical paths | yes |  |
| Exploratory | charters per area | no |  |
| Manual regression | device matrix | no |  |

## 3. Critical paths (must be automated)
1. Sign up → first value
2. Purchase → receipt
3. Cancel → access ends correctly
4. Export → file usable
5. Delete account → data gone
6. Recover account → access restored

## 4. Environments and data
| Environment | Purpose | Data | Refresh |
| --- | --- | --- | --- |
| Local |  | synthetic |  |
| Staging |  | synthetic, production-shaped |  |
| Production |  | real | — |

## 5. Non-functional passes
- [ ] Accessibility: scan + keyboard + screen reader + AT user
- [ ] Performance: p95 against budget on low-end device and slow network
- [ ] Load: 3–5× expected peak, failure point identified
- [ ] Security: authorisation matrix, dependency and secret scan
- [ ] Resilience: dependency killed, network dropped, token expired
- [ ] Recovery: restore performed and timed
- [ ] Localisation: smoke test per locale
- [ ] Upgrade: previous version → this version, data intact

## 6. Exit criteria
- [ ] No open critical or high defect on a critical path
- [ ] All automated critical paths green on the release commit
- [ ] Accessibility pass recorded, with known issues listed
- [ ] Restore drill result recorded
- [ ] Signed off by <name>, who did not build it
