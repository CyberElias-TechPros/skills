---
name: security
description: Use when designing, reviewing or testing the security of an application — threat modelling, attack trees, secure code review, penetration testing, API and authentication abuse, and hardening. Synthesised from eight agent skills on application security and offensive testing.
license: CC-BY-4.0
version: "1.0.0"
---

# Security — master skill

Security work is prioritisation under uncertainty. The goal is not a clean scanner report; it is that
the paths an attacker would actually take are closed, and that you can prove it.

## When to use this

- Designing any feature that touches identity, money, personal data or privileged action.
- Reviewing a change before it ships (secure code review).
- Before launch, before an enterprise sale, and after any incident.

## Threat modelling, 60 minutes

1. **Draw the system** — components, data stores, trust boundaries, external services.
2. **List assets**: credentials, personal data, money movement, admin capability, availability.
3. **List actors**: anonymous internet, authenticated user, malicious user, insider, automated bot.
4. **For each boundary, ask STRIDE**: spoofing, tampering, repudiation, disclosure, denial of
   service, elevation.
5. **Add business-logic abuse** — the attacks scanners never find: price manipulation, coupon reuse,
   trial farming, referral fraud, enumeration, race conditions on limited resources.
6. **Each threat gets a control, an owner and a test.** Unmitigated threats are accepted in writing.

## Attack trees

- Start from the attacker's goal ("withdraw funds without depositing", "read another tenant's data").
- Decompose into OR/AND paths until each leaf is testable.
- Cost each leaf: skill, access, time. Cheap leaves are your priority, not exotic ones.
- Re-run the tree after every architecture change; attack trees decay faster than code.

## Controls that prevent most real breaches

| Risk | Control |
| --- | --- |
| Broken object-level authorisation | Authorise every object access server-side, per request |
| Account takeover | MFA, credential-stuffing defence, breached-password checks, session revocation |
| Injection | Parameterised queries, output encoding, no string-built SQL or shell |
| SSRF | Allowlist egress, block link-local and metadata addresses |
| Insecure defaults | Deny by default; explicit grants; no public buckets |
| Secrets exposure | Secret manager, scanning in CI, rotation, no secrets in client or git |
| Supply chain | Pinned dependencies, SBOM, provenance, review of new packages |
| Business-logic abuse | Rate limits, invariants, idempotency, server-side price and permission checks |
| Enumeration | Uniform responses, rate limits, no sequential ids in public APIs |

## Secure code review

Read for these, in this order:

1. **Who can reach this code, and with what identity?** Trace the authorisation path.
2. **What input crosses a trust boundary?** Validate at the boundary, encode at the sink.
3. **What happens on replay, retry, concurrency?** Look for check-then-act.
4. **What is logged, and does it contain personal data or credentials?**
5. **What fails open?** Every error path should fail closed.

## API and authentication testing

- Enumerate every endpoint, then try: no token, expired token, other user's token, other tenant's
  token, lower-privilege role, forged claims.
- Test **object ids**: replace yours with someone else's, sequentially and by guess.
- Test **verbs and content types**: `PUT` where `GET` is expected, `text/plain` bodies, HTTP method
  override headers.
- Test **mass assignment**: send fields you should not be able to set (role, price, owner).
- Test **rate limits and lockouts**; confirm they exist and are per-identity, not per-IP only.
- GraphQL: introspection in production, query depth and cost limits, field-level authorisation.
- gRPC: reflection exposure, metadata trust, deadline handling.

## Penetration testing

- Scope it precisely: URLs, roles, tenants, environments, and what is out of bounds.
- Provide test accounts for each role and tenant, and a staging environment that resembles production.
- Ask for reproduction steps and business impact, not just a severity label.
- Retest after fixes; an unverified fix is a hope.
- Independent testers only — self-assessment does not count for a gate.

## Bug bounty and disclosure

- Publish a `security.txt` and a disclosure policy with a contact and a response window.
- Define scope, safe harbour and reward bands; triage within days, not weeks.
- Track duplicates and known issues so researchers do not report the same thing forever.
- Treat researcher relationships as an asset; the alternative is public disclosure.

## Hardening baseline

- [ ] MFA available to users, mandatory for staff and admin
- [ ] Least privilege for service accounts and CI; no long-lived keys
- [ ] Encryption in transit and at rest; key rotation defined
- [ ] Audit log for privileged actions, immutable and retained
- [ ] Dependency and secret scanning in CI; patch SLA by severity
- [ ] Backups encrypted and restore tested
- [ ] Rate limits and quotas on public and expensive endpoints
- [ ] WAF/edge protection where exposed, with alerts
- [ ] Incident plan with notification duties and named commander
- [ ] ASVS level chosen and evidenced (L1 minimum, L2 for money or health)

## Anti-patterns

- Treating compliance as security.
- Hiding behind a scanner while authorisation is broken.
- Blocking on low-risk findings while a critical one sits open.
- Security review after the code is merged.
- "Internal only" as an access control.
- A penetration test with no retest.

## What the merge took from where

- **Security hardening and secure-by-default practice** — Addy Osmani.
- **Penetration testing and senior security craft** — Alireza Rezvani.
- **Attack trees and threat-to-control mapping** — wshobson/agents.
- **Security code review** — Jeffallan.
- **API abuse and offensive technique** — Claude-Red.
- **Bug bounty operations** — Claude-BugHunter.
- **Added here** — the 60-minute threat model, the control-to-risk table, and the object-level
  authorisation test set.

## Sources

| Source repository | Original skill | Stars | Licence | Vendored copy |
| --- | --- | --- | --- | --- |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | `skills/security-and-hardening/SKILL.md` | 123827 | MIT | `sources/addyosmani--security-and-hardening.md` |
| [wshobson/agents](https://github.com/wshobson/agents) | `plugins/security-scanning/skills/attack-tree-construction/SKILL.md` | 43392 | MIT | `sources/wshobson--plugins-security-scanning-attack-tree-construction.md` |
| [wshobson/agents](https://github.com/wshobson/agents) | `plugins/security-scanning/skills/threat-mitigation-mapping/SKILL.md` | 43392 | MIT | `sources/wshobson--plugins-security-scanning-threat-mitigation-mapping.md` |
| [elementalsouls/Claude-BugHunter](https://github.com/elementalsouls/Claude-BugHunter) | `skills/bug-bounty/SKILL.md` | 37090 | MIT | `sources/elementalsouls--bug-bounty.md` |
| [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) | `engineering-team/skills/security-pen-testing/SKILL.md` | 31112 | MIT | `sources/alirezarezvani--engineering-team-security-pen-testing.md` |
| [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) | `engineering-team/skills/senior-security/SKILL.md` | 31112 | MIT | `sources/alirezarezvani--engineering-team-senior-security.md` |
| [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills) | `plugin/skills/security-reviewer/SKILL.md` | 12643 | MIT | `sources/jeffallan--plugin-security-reviewer.md` |
| [SnailSploit/Claude-Red](https://github.com/SnailSploit/Claude-Red) | `Skills/api/offensive-api-security/SKILL.md` | 12046 | MIT | `sources/snailsploit--api-offensive-api-security.md` |

All sources are MIT licensed; full text and copyright notices in [`/THIRD-PARTY-NOTICES.md`](../../THIRD-PARTY-NOTICES.md).

---

## Repository pack (SEC-20) — verified 2026-12-10

Twenty links, chosen by hand and checked on the date above. They are pointers, not endorsements: nothing here was executed, and no licence assumption is safe until you read the repository's own file.

| # | Repository | What it is | Licence | State |
|---|---|---|---|---|
| 1 | [ASVS](https://github.com/OWASP/ASVS) | Testing / evaluation tool | CC-BY-SA-4.0 | active |
| 2 | [CheatSheetSeries](https://github.com/OWASP/CheatSheetSeries) | Testing / evaluation tool | CC-BY-SA-4.0 | active |
| 3 | [semgrep](https://github.com/semgrep/semgrep) | Testing / evaluation tool | LGPL-2.1 | active |
| 4 | [zaproxy](https://github.com/zaproxy/zaproxy) | Testing / evaluation tool | Apache-2.0 | active |
| 5 | [scorecard](https://github.com/ossf/scorecard) | Testing / evaluation tool | Apache-2.0 | active |
| 6 | [security-audit-skill](https://github.com/cloudflare/security-audit-skill) | Agent skill | MIT | active |
| 7 | [trivy](https://github.com/aquasecurity/trivy) | Testing / evaluation tool | Apache-2.0 | active |
| 8 | [nuclei](https://github.com/projectdiscovery/nuclei) | Testing / evaluation tool | MIT | active |
| 9 | [gitleaks](https://github.com/gitleaks/gitleaks) | Testing / evaluation tool | MIT | active |
| 10 | [prowler](https://github.com/prowler-cloud/prowler) | Testing / evaluation tool | Apache-2.0 | active |
| 11 | [juice-shop](https://github.com/juice-shop/juice-shop) | Testing / evaluation tool | MIT | active |
| 12 | [osv-scanner](https://github.com/google/osv-scanner) | Testing / evaluation tool | Apache-2.0 | active |
| 13 | [wazuh](https://github.com/wazuh/wazuh) | Testing / evaluation tool | NOASSERTION | active |
| 14 | [falco](https://github.com/falcosecurity/falco) | Testing / evaluation tool | Apache-2.0 | active |
| 15 | [checkov](https://github.com/bridgecrewio/checkov) | Testing / evaluation tool | Apache-2.0 | active |
| 16 | [DependencyCheck](https://github.com/dependency-check/DependencyCheck) | Testing / evaluation tool | Apache-2.0 | active |
| 17 | [suricata](https://github.com/OISF/suricata) | Testing / evaluation tool | GPL-2.0 | active |
| 18 | [threat-dragon](https://github.com/OWASP/threat-dragon) | Professional playbook | Apache-2.0 | active |
| 19 | [WebGoat](https://github.com/WebGoat/WebGoat) | Reference implementation | NOASSERTION | active |
| 20 | [zeek](https://github.com/zeek/zeek) | Testing / evaluation tool | NOASSERTION | active |

Roles that draw on this pack: `C2` `C8` `C9` `C12` `L1` `L3` `L4` `L5` `E4` `E5` `H2`.

Ask the whole directory with `skillrouter ask "…"`, or call the `search_repositories` MCP tool.
