# AdSense readiness

The app is **ready**, not **approved**. Approval depends on a publisher account, a domain you own and
Google's review; this repository supplies everything a review checks in the code and the content, and
keeps advertising off until you decide otherwise.

```console
python3 tools/ads.py --status
python3 tools/ads.py --enable ca-pub-1234567890123456 1234567890
python3 tools/build_app.py
python3 tools/ads.py --disable        # and rebuild: literally back to the strict build
```

## What the switch changes

| With ads **off** (default) | With ads **on** |
|---|---|
| No ad markup, no `ads.js`, no `ads.txt` | One labelled unit on content pages, `ads.js`, `ads.txt` |
| CSP: `default-src 'self'; … script-src 'self'` | Same policy plus exactly Google's ad origins |
| Privacy page describes an ad-free app, with a section explaining what would change | Same text, and the Advertising section is now the operative one |
| No third-party request is possible | Google's loader loads **only after** the reader chooses "Allow ads" |

`tools/ads.py --enable` writes `site.config.json` (`ads.client`, `ads.slot`) and rewrites the
`Content-Security-Policy` value in `vercel.json`, from which the generated `_headers` file is derived.
`--disable` restores the strict policy byte for byte. The bundle is generated, so `build_app.py
--check` fails if the committed state and the config disagree.

## The content a review looks for — and what exists

| Requirement | Where |
|---|---|
| Original, substantial content | 267 verified repositories, 14 packs, 53 roles, 72 area pages; 423 documents, median ~340 words, every claim dated |
| Clear navigation | Header, five-tab bar, generated navigation, four-column footer on every page |
| Privacy policy, linked site-wide | `/privacy/`, footer "Trust" column |
| Terms, refunds, accessibility, licences | `/terms/`, `/refunds/`, `/accessibility/`, `/licences/` |
| About the site and its method | `/about/`, `/faq/` (11 questions answered in visible text and `FAQPage` markup) |
| Contact | The address on `/privacy/` and in `SECURITY.md` must be a mailbox you actually read — replace the `your-domain.example` placeholders before applying |
| Crawlable pages, sitemap | 417 indexable URLs, sitemap emitted when `baseUrl` is set, canonical on every page |
| Ad crawler allowed | `robots.txt` names `Mediapartners-Google` and `AdsBot-Google` explicitly |
| Publisher verification | `<meta name="google-adsense-account">` plus `ads.txt` appear only when configured |
| Consent before ad requests | `ads.js`: no script, no request, no cookie until "Allow ads" |

## What only the owner can do

1. **Buy the domain and set `baseUrl`.** Ads on a host subdomain are harder to approve, and `ads.txt`
   needs a real origin to be useful.
2. **Create the AdSense account** and add the site. Verify it with the `ads.txt` or the meta tag the
   build writes once a client ID is configured.
3. **Configure a Google-certified consent message** (AdSense → Privacy & messaging) for EEA, UK and
   Switzerland. The in-app notice is the app-side gate; it does not replace the certified CMP Google
   requires for those regions.
4. **Replace the placeholder mailboxes** in the legal pages (`privacy@…`, `security@…`) with addresses
   that receive mail. An unreachable contact is a common review rejection.
5. **Get traffic.** AdSense does not approve empty sites; this one has content and no visitors until
   it is launched. Launch first, apply second.
6. **Add payment and tax details**, and keep the account in good standing.

## Placement policy, enforced in code

- Ads appear **only** on `/repo/…`, `/area/…`, `/role/…`, `/pack/…` — pages with a real article.
- **Never** on `/search/`, `/saved/`, `/compare/`, `/audit/`, `/more/`, `/play/`, `/faq/`, the legal
  pages, `/404.html`, or anywhere in the planner product. Those are thin, personal, transactional, or
  behind a login.
- **Never inside the Android app.** AdSense is a web product; mobile ads are AdMob's programme, with
  its own policies. The same bundle ships in the APK, so `ads.js` detects the Capacitor shell and
  removes the unit before making a request. This app carries no mobile ads.
- One unit per page, below the content, labelled **Advertisement**. No sticky units, no interstitials,
  no auto-refresh, no "click to continue", no ads disguised as navigation or download buttons.

## Policy traps this build already avoids

- **No incentivised clicks** and no copy asking for them.
- **No ads on error or "thank you" pages**; the 404 is excluded by path.
- **No auto-refresh** of ad slots; the loader runs once per page load.
- **No refresh on SPA navigation**: hash changes do not reload or re-push a unit.
- **No personal data in ad targeting**: the catalogue has no accounts and sends no identifiers.
- **Consent is a real choice**: "No ads" means no request at all; it is stored on-device and can be
  changed from **Ad settings** in the footer.
- **`ads.txt` is exact**: `google.com, pub-…, DIRECT, f08c47fec0942fa0`.

## Expectation management

This is a niche, professional catalogue. AdSense on 400-odd repository pages will earn very little
until traffic is substantial, and it changes the app's central promise from "no network at runtime" to
"no network unless you allow ads". The default build keeps the promise. Turn ads on when the traffic
justifies the trade, and keep the consent gate honest — an extra cent is not worth the trust the
catalogue is built on.

## Verify

```console
python3 -m unittest app.tests.test_ads      # 18 tests: off by default, on by consent, placement
python3 tools/build_app.py --check          # bundle matches the switch
python3 tools/ads.py --status
```

When the switch is on, also check by hand: the CSP in the response headers, `GET /ads.txt`, the
consent notice on a `/repo/…` page, its absence on `/search/`, and DevTools → Network showing **no**
Google request before "Allow ads".
