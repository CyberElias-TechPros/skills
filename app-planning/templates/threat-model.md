# Threat model — <app name>

**Version:** v0.1 · **Owner:** <name> · **Review:** <date> · **ASVS target:** L<1/2/3>

## 1. Assets
| Asset | Why it matters | Where it lives | Sensitivity |
| --- | --- | --- | --- |
| Accounts |  |  |  |
| Personal data |  |  |  |
| Payment capability |  |  |  |
| Admin functions |  |  |  |
| Reputation / availability |  |  |  |

## 2. Actors
| Actor | Capability | Motivation |
| --- | --- | --- |
| Anonymous internet |  |  |
| Authenticated user |  |  |
| Malicious user |  |  |
| Insider / support staff |  |  |
| Automated bot |  |  |
| Competitor / scraper |  |  |

## 3. Entry points
<Every surface where input crosses a trust boundary: API, webhooks, uploads, deep links, admin
panel, support tooling, third-party callbacks, imports.>

## 4. Threats and controls
| # | Threat (STRIDE) | Path | Control | Verified by | Residual risk |
| --- | --- | --- | --- | --- | --- |
| 1 | Spoofing |  |  |  |  |
| 2 | Tampering |  |  |  |  |
| 3 | Repudiation |  |  |  |  |
| 4 | Information disclosure |  |  |  |  |
| 5 | Denial of service |  |  |  |  |
| 6 | Elevation of privilege |  |  |  |  |

## 5. Business-logic abuse
| Abuse | How it pays the attacker | Control | Cost to attacker |
| --- | --- | --- | --- |
| Trial farming |  |  |  |
| Referral abuse |  |  |  |
| Payment fraud / chargeback |  |  |  |
| SMS or email pumping |  |  |  |
| Scraping |  |  |  |
| Free-tier resource abuse |  |  |  |

## 6. Assumptions this model rests on
<If any of these stop being true, the model is void.>
