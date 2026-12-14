---
name: security-hardening
description: Keep the promise that the catalogue is inert and the planner protects its users: no third-party code, no session leaks, no unauthenticated write path. Use when working on SEC-20 concerns in the Skills Directory repository; 12 verified sources, this app's gates and its anti-patterns.
license: CC-BY-4.0
version: "1.0.0"
metadata:
  pack: SEC-20
  areas: R1, T5, T9
  domain-master: skills/security/SKILL.md
---

# Security hardening and threat modelling

Keep the promise that the catalogue is inert and the planner protects its users: no third-party code, no session leaks, no unauthenticated write path.

## When to use this

- Any new route, form, cookie, file read or dependency.
- A dependency advisory lands.
- Before opening the product to a wider audience.

## What this app already does

- Both servers send a shared header set from `planner/security.py`: CSP without inline script, `frame-ancestors 'none'`, nosniff, strict referrer, HSTS only over HTTPS.
- Sessions are `SameSite=Lax` cookies checked against the request origin; passwords are PBKDF2 hashes; rate limits are in memory (one process).
- The static app has no server surface, and its CSP forbids third-party origins; keep it that way rather than adding a widget.

## Procedure

1. Write the threat model for the change: assets, actors, entry points, what an attacker gains.
2. Check the three classics first: authorisation on every object read, injection at every boundary, secrets in the environment only.
3. Escape at render, validate at the edge; never build HTML from user strings.
4. Keep cookies `HttpOnly`, `Secure` behind TLS, `SameSite=Lax` or stricter.
5. Run the scanners and read their output; a green scan is not a review.
6. Write the residual risk down where the owner will see it.

## Gates — none of these may fail

```console
python3 directory/audit/scan.py directory router tools app planner --fail-on-high-code
python3 -m unittest discover -s planner/tests -t .
```

## Anti-patterns in this app

- Trusting `X-Forwarded-Proto` from any client — only from a proxy you control.
- An object lookup by id without an ownership check.
- Disabling a header to make an embed work.

## Sources — 12 verified repositories

| Repository | Licence | State | Verified | What it is |
|---|---|---|---|---|
| [`OWASP/threat-dragon`](https://github.com/OWASP/threat-dragon) | Apache-2.0 (permissive) | active | 2026-12-10 | An open source threat modeling tool from OWASP |
| [`OWASP/CheatSheetSeries`](https://github.com/OWASP/CheatSheetSeries) | CC-BY-SA-4.0 (docs) | active | 2026-12-10 | The OWASP Cheat Sheet Series was created to provide a concise collection of high value information on… |
| [`juice-shop/juice-shop`](https://github.com/juice-shop/juice-shop) | MIT (permissive) | active | 2026-12-10 | OWASP Juice Shop: Probably the most modern and sophisticated insecure web application |
| [`OWASP/ASVS`](https://github.com/OWASP/ASVS) | CC-BY-SA-4.0 (docs) | active | 2026-12-10 | Application Security Verification Standard |
| [`dependency-check/DependencyCheck`](https://github.com/dependency-check/DependencyCheck) | Apache-2.0 (permissive) | active | 2026-12-10 | OWASP dependency-check is a software composition analysis utility that detects publicly disclosed… |
| [`cloudflare/security-audit-skill`](https://github.com/cloudflare/security-audit-skill) | MIT (permissive) | active | 2026-12-10 | A coding-agent skill for multi-phase security audits with independently verified, machine-readable findings |
| [`gitleaks/gitleaks`](https://github.com/gitleaks/gitleaks) | MIT (permissive) | active | 2026-12-10 | Find secrets with Gitleaks 🔑 |
| [`projectdiscovery/nuclei`](https://github.com/projectdiscovery/nuclei) | MIT (permissive) | active | 2026-12-10 | Nuclei is a fast, customizable vulnerability scanner powered by the global security community and built on a… |
| [`google/osv-scanner`](https://github.com/google/osv-scanner) | Apache-2.0 (permissive) | active | 2026-12-10 | Vulnerability scanner written in Go which uses the data provided by https://osv.dev |
| [`prowler-cloud/prowler`](https://github.com/prowler-cloud/prowler) | Apache-2.0 (permissive) | active | 2026-12-10 | Prowler is the world’s most widely used open-source cloud security platform that automates security and… |
| [`semgrep/semgrep`](https://github.com/semgrep/semgrep) | LGPL-2.1 (weak) | active | 2026-12-10 | Lightweight static analysis for many languages. Find bug variants with patterns that look like source code. |
| [`aquasecurity/trivy`](https://github.com/aquasecurity/trivy) | Apache-2.0 (permissive) | active | 2026-12-10 | Find vulnerabilities, misconfigurations, secrets, SBOM in containers, Kubernetes, code repositories, clouds… |

These are catalogue rows verified on 2026-12-10; the licence shown is what GitHub reports. Read a licence before copying code, and prefer the repository's own documentation over any summary. The generic method for this discipline is [`skills/security/SKILL.md`](../../security/SKILL.md); this file is the app-specific procedure derived from it and from these sources.

---

Generated by `tools/build_atlas.py` from `tools/atlas_source.py` and `app/data/catalogue.json`. Do not edit by hand.
