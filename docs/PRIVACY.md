# Privacy

The short version: the app collects nothing, sends nothing, and has no way to.

## What the app does

- **No network at runtime.** The catalogue, the plan, the roles and the audit all ship inside the
  bundle. A search is computed on the device. The only outbound links are ones a reader taps
  (GitHub, an issue form) and they open in the browser.
- **No accounts.** There is nothing to sign in to and no server to sign in to.
- **No analytics, no crash reporting, no advertising, no third-party SDKs.** `vercel.json` sends
  `Permissions-Policy: geolocation=(), camera=(), microphone=()` and a Content-Security-Policy that
  allows only the app's own origin.
- **No fonts, images or scripts from anyone else's server** — everything is generated and bundled.

## What is stored, and where

Saved rows, the compare list, plan statuses, the audit selection, the theme and the language live in
`localStorage` on the device, under the key `sd.v2`. They never leave it. Clearing the app's storage —
or the browser's site data — deletes them, and the app cannot recover them.

Export (More → Export plan) writes one JSON file containing exactly those settings. It goes wherever
you put it. Import reads the same file. That is the whole backup and the whole "sync" story.

## What the repository's tooling sees

The catalogue is refreshed by a GitHub Actions workflow that calls the public GitHub API for
repository metadata (licence, archived state, last push). That is a server-to-server call about
public repositories; it involves no reader of the app and no personal data.

## Contact

Open an issue at https://github.com/CyberElias-TechPros/skills/issues — the same channel the app's
"Report this row" button uses.
