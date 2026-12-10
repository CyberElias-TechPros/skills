# Security — 20 repositories

*Pack `SEC-20` · verified 2026-12-10 · 20 slots · 20 unique repositories*

**What this pack is for.** Threat-model, test, detect and respond — with the reference standards and the tooling that implements them.

**Who draws on it.** C9 H2 C2 C8 L4 L5 C12

| # | Repository | Type | Q | Stars | Licence | Last push | What it contributes (repository's own summary) |
|---|---|---|---:|---:|---|---|---|
| 1 | [OWASP/ASVS](https://github.com/OWASP/ASVS) | Testing / evaluation tool | 3 | 3,875 | CC-BY-SA-4.0 | 2026-12-08 | Application Security Verification Standard |
| 2 | [OWASP/CheatSheetSeries](https://github.com/OWASP/CheatSheetSeries) | Testing / evaluation tool | 4 | 34,392 | CC-BY-SA-4.0 | 2026-12-10 | The OWASP Cheat Sheet Series was created to provide a concise collection of high value information on … |
| 3 | [semgrep/semgrep](https://github.com/semgrep/semgrep) | Testing / evaluation tool | 4 | 18,278 | LGPL-2.1 | 2026-12-10 | Lightweight static analysis for many languages. Find bug variants with patterns that look like source code. |
| 4 | [zaproxy/zaproxy](https://github.com/zaproxy/zaproxy) | Testing / evaluation tool | 4 | 16,412 | Apache-2.0 | 2026-12-09 | The ZAP by Checkmarx Core project |
| 5 | [ossf/scorecard](https://github.com/ossf/scorecard) | Testing / evaluation tool | 3 | 5,913 | Apache-2.0 | 2026-12-08 | OpenSSF Scorecard - Security health metrics for Open Source |
| 6 | [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) | Agent skill | 5 | 83,798 | MIT | 2026-12-09 | A coding-agent skill for multi-phase security audits with independently verified, machine-readable findings |
| 7 | [aquasecurity/trivy](https://github.com/aquasecurity/trivy) | Testing / evaluation tool | 4 | 40,123 | Apache-2.0 | 2026-12-09 | Find vulnerabilities, misconfigurations, secrets, SBOM in containers, Kubernetes, code repositories, clouds … |
| 8 | [projectdiscovery/nuclei](https://github.com/projectdiscovery/nuclei) | Testing / evaluation tool | 4 | 33,667 | MIT | 2026-12-09 | Nuclei is a fast, customizable vulnerability scanner powered by the global security community and built on a … |
| 9 | [gitleaks/gitleaks](https://github.com/gitleaks/gitleaks) | Testing / evaluation tool | 4 | 31,699 | MIT | 2026-12-09 | Find secrets with Gitleaks 🔑 |
| 10 | [prowler-cloud/prowler](https://github.com/prowler-cloud/prowler) | Testing / evaluation tool | 4 | 15,422 | Apache-2.0 | 2026-12-09 | Prowler is the world’s most widely used open-source cloud security platform that automates security and … |
| 11 | [juice-shop/juice-shop](https://github.com/juice-shop/juice-shop) | Testing / evaluation tool | 4 | 14,719 | MIT | 2026-12-08 | OWASP Juice Shop: Probably the most modern and sophisticated insecure web application |
| 12 | [google/osv-scanner](https://github.com/google/osv-scanner) | Testing / evaluation tool | 4 | 11,748 | Apache-2.0 | 2026-12-09 | Vulnerability scanner written in Go which uses the data provided by https://osv.dev |
| 13 | [wazuh/wazuh](https://github.com/wazuh/wazuh) | Testing / evaluation tool | 3 | 18,169 | NOASSERTION (unclear) | 2026-12-10 | Wazuh - The Open Source Security Platform. Unified XDR and SIEM protection for endpoints and cloud workloads. |
| 14 | [falcosecurity/falco](https://github.com/falcosecurity/falco) | Testing / evaluation tool | 3 | 9,676 | Apache-2.0 | 2026-12-09 | Cloud Native Runtime Security |
| 15 | [bridgecrewio/checkov](https://github.com/bridgecrewio/checkov) | Testing / evaluation tool | 3 | 9,211 | Apache-2.0 | 2026-12-02 | Prevent cloud misconfigurations and find vulnerabilities during build-time in infrastructure as code, … |
| 16 | [dependency-check/DependencyCheck](https://github.com/dependency-check/DependencyCheck) | Testing / evaluation tool | 3 | 7,821 | Apache-2.0 | 2026-12-09 | OWASP dependency-check is a software composition analysis utility that detects publicly disclosed … |
| 17 | [OISF/suricata](https://github.com/OISF/suricata) | Testing / evaluation tool | 3 | 7,011 | GPL-2.0 | 2026-12-10 | Suricata is a network Intrusion Detection System, Intrusion Prevention System and Network Security … |
| 18 | [OWASP/threat-dragon](https://github.com/OWASP/threat-dragon) | Professional playbook | 3 | 1,719 | Apache-2.0 | 2026-12-09 | An open source threat modeling tool from OWASP |
| 19 | [WebGoat/WebGoat](https://github.com/WebGoat/WebGoat) | Reference implementation | 2 | 9,524 | NOASSERTION (unclear) | 2026-12-09 | WebGoat is a deliberately insecure application |
| 20 | [zeek/zeek](https://github.com/zeek/zeek) | Testing / evaluation tool | 2 | 8,351 | NOASSERTION (unclear) | 2026-12-10 | Zeek is a powerful network analysis framework that is much different from the typical IDS you may know. |

## Standards context

OWASP ASVS 5.0 (level 1 for a first release; level 2 once money or health data is in scope), the OWASP Cheat Sheet Series as implementation guidance, and NIST SSDF (SP 800-218) as the process frame. For payments, keep card capture in a hosted checkout and PCI DSS scope stays a self-assessment questionnaire rather than an audit.


**Q** is a 1–5 adoption and maintenance signal computed from stars, last push and licence clarity. It is not a review. **⚠** = archived or dormant at the verification date (the repository still exists and is still readable; it is just not maintained).

## Honest notes on this pack

- **Low adoption signal, Q≤2 (2):** WebGoat/WebGoat, zeek/zeek. Q combines stars, last push and licence clarity, so this flag means one of three things: a narrow audience (standards bodies, specialist tools), a young repository, or a licence GitHub could not classify. None of those is a reason to skip a row without reading it — and none of them is a reason to trust it either.
- **Copyleft (1):** OISF/suricata. Fine to use and link; the obligations attach if you redistribute modified code or, for AGPL, offer it as a network service.

## How to use the pack

1. Start with rows 1–5. They are hand-picked entry points for this domain, not the most-starred repositories in it. After row 5 the order is by the automated signal.
2. Read the licence column before you copy a line of code. Linking is always safe; copying is not.
3. Take the *practice* from the playbooks, the *mechanism* from the frameworks, and the *pass/fail* from the test tools.

← [Directory index](../README.md) · [All packs](.) · [Roles](../roles/README.md)
