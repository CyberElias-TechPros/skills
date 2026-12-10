# Architecture description — <app name>

**Version:** v0.1 · **Owner:** <name> · **Reviewers:** <name> · **Linked ADRs:** `DEC-###`

## 1. Context
<Who uses it, what it connects to, what is outside the boundary. One paragraph plus a context diagram.>

## 2. Containers
| Container | Responsibility | Tech | Scaling unit | Owner |
| --- | --- | --- | --- | --- |
| Web client |  |  |  |  |
| API |  |  |  |  |
| Worker / scheduler |  |  |  |  |
| Database |  |  |  |  |
| Object storage |  |  |  |  |
| Search |  |  |  |  |

## 3. Data flow
<Numbered path for the two most important flows. Mark where personal data crosses a boundary.>

## 4. Trust boundaries and failure domains
| Boundary | What crosses it | Protection | If it fails |
| --- | --- | --- | --- |
|  |  |  |  |

## 5. Key decisions (one line each, full reasoning in the decision register)
| Decision | Chosen | Rejected | Reversibility | ADR |
| --- | --- | --- | --- | --- |
| Platform |  |  | one-way | `DEC-001` |
| Data store |  |  |  |  |
| Tenancy |  |  |  |  |
| Identity |  |  |  |  |
| Async model |  |  |  |  |

## 6. Non-functional targets
<Copy from the specification. Architecture exists to meet these numbers.>

## 7. Capacity and cost
| Dimension | Now | 10× | First bottleneck | Mitigation |
| --- | --- | --- | --- | --- |
| Requests/s |  |  |  |  |
| Storage |  |  |  |  |
| Monthly cost |  |  |  |  |

## 8. Operability
<Deploy, observe, roll back, restore. What the on-call person needs, in order.>

## 9. Known debt and deliberate compromises
| Compromise | Why | Cost later | Trigger to fix |
| --- | --- | --- | --- |
|  |  |  |  |
