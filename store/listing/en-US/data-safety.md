# Play "Data safety" answers, and why each one is true

The form asks what the app collects and shares. These answers come from the code, not from optimism.
Re-read this file whenever the app gains a network call, an account or a third-party SDK — at that
moment, "no data collected" stops being true and this page becomes the bug.

| Question | Answer | Why |
|---|---|---|
| Does your app collect or share any of the required user data types? | **No** | The app has no accounts, no analytics, no crash reporter, no ads and no network request at runtime. `app/app.js` fetches only its own bundle; `vercel.json` allows only the app's own origin. |
| Is all of the user data encrypted in transit? | **Not applicable** | Nothing is transmitted. The host serves the bundle over HTTPS, but no user data leaves the device. |
| Do you provide a way for users to request that their data be deleted? | **Not applicable** | No account and no server-side data exist; clearing site data deletes everything the app stores. |
| Data types: location, personal info, financial info, health, messages, photos, files, contacts, calendar, app activity, web browsing, app info and performance, device or other IDs | **None** | `localStorage` under `sd.v2` holds saved rows, plan ticks, theme and language. It never leaves the device, is not tied to an identity, and is not "collected" in Play's sense. |
| Is data collected by a third party? | **No** | No SDK, no font host, no CDN, no script from another origin. |
| Is the app directed at children? | **No** | Professional reference material; target audience is 18+ (or 13+ where the store requires a choice). |

## The two places personal data does exist — and why the app is still "no collection"

- **The hosted planner product** (`planner.<domain>`) has accounts and payments, and its privacy policy
  covers them. It is a website, not part of the Android app; the app does not call it.
- **GitHub** is reached only when the reader taps "Open on GitHub", which opens the browser. The store's
  data-safety form is about the app's own behaviour, and this is a user-initiated link-out.

## Checklist before uploading

1. `grep -rn "fetch(\|XMLHttpRequest\|navigator.sendBeacon" app/app.js app/core.js` shows only the
   bundle's own data files.
2. `grep -rn "https://" app/index.html` shows only canonical/OG URLs from the pre-rendered build.
3. The privacy policy URL in the listing returns 200 and says the same thing as
   `docs/legal/privacy.md`.
4. If any of the above changed, edit this file **and** the listing before the upload — Play treats a
   mismatch as a policy violation, not a typo.
