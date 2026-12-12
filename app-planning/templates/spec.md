# Specification — <app name> v<release>

**Owner:** <name> · **Reviewers:** <names> · **Status:** draft / agreed · **Linked:** `ASM-###`, `DEC-###`

## 1. Context
| Item | Value |
| --- | --- |
| Problem | <one sentence> |
| Primary user | <segment> |
| Success metric | <metric, target, date> |
| Out of scope | <explicit list> |

## 2. Roles and permissions
| Role | Can do | Cannot do |
| --- | --- | --- |
|  |  |  |

## 3. Functional requirements
> Every requirement: `REQ-###` · statement · Given/When/Then · verification method · source.
> A requirement with no verification method is a preference.

### 3.1 <Module>
**REQ-001** — <statement>
- **Given** … **When** … **Then** …
- **Verified by:** <test / demonstration / inspection>
- **Source:** <interview, law, store policy, buyer questionnaire>

### 3.2 <Module>
…

## 4. Lifecycles and states
<State diagram or table per lifecycle: subscription, order, booking, invite, account.>

| State | Entered when | User can | System does | Exits to |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

## 5. Non-functional requirements
| Attribute | Target | Measured by | Owner |
| --- | --- | --- | --- |
| Latency p95 |  |  |  |
| Availability |  |  |  |
| RPO / RTO |  |  |  |
| Concurrency |  |  |  |
| Cost per request |  |  |  |
| Devices / OS floor |  |  |  |
| Accessibility | WCAG 2.2 AA | audit |  |
| Offline behaviour |  |  |  |

## 6. Screens and states
| Screen | Entry points | States designed | Notes |
| --- | --- | --- | --- |
|  | deep link, notification, nav | loading, empty, error, offline, success |  |

## 7. Data
<Entity names, fields added by this release, classification, retention. Link the data dictionary.>

## 8. Integrations
| System | Purpose | Auth | Rate limit | Failure behaviour | Owner |
| --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |

## 9. Dependencies and approvals
| Dependency | Blocks | Lead time | Status | Fallback |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

## 10. Risks introduced by this release
| Risk | Impact | Mitigation | Owner |
| --- | --- | --- | --- |
|  |  |  |  |

## 11. Definition of done
- [ ] Acceptance criteria met and demonstrated
- [ ] Accessibility pass on new screens
- [ ] Instrumentation verified
- [ ] Error, empty and offline states implemented
- [ ] Documentation and changelog updated
- [ ] Rollback path known
- [ ] Support briefed
