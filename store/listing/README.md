# Store listing

The texts are here so a release is a copy-paste, not an evening of writing. They are also the only
part of a store submission this repository can honestly prepare: screenshots have to come off a real
screen, and the upload needs the developer account.

| File | Field | Limit |
|---|---|---|
| `en-US/title.txt` | App name | 30 characters |
| `en-US/short_description.txt` | Short description | 80 characters |
| `en-US/full_description.txt` | Full description | 4000 characters |
| `en-US/changelog.txt` | "What's new" for the next upload | 500 characters |
| `../PRIVACY.md` (repository `docs/PRIVACY.md`) | Privacy policy — publish it at a public URL | — |

## Before uploading

1. `sh tools/build_apk.sh release` with a keystore — see `docs/APK-RELEASE.md`.
2. Bump `versionCode` and `versionName` in `app/android/app/build.gradle`.
3. `python3 tools/build_app.py --check` — a stale bundle must not ship.
4. Edit `en-US/changelog.txt` so it describes *this* version, not the last one.

## Screenshots to take, and why these

The app's own screens, captured on a device or emulator at 1080×1920 (portrait) — Play requires at
least two, and a listing built from mock-ups would misrepresent the product:

1. **Search** with a real query typed ("load testing a checkout flow") and its results, so the
   "because" line and the badges are visible.
2. **A row page** — licence class, state, quality, verified date and the GitHub button.
3. **Plan** with a few areas marked done and skipped, so the progress ring is not at zero.
4. **Capability audit** after running it, showing the thirteen-segment strip.
5. **More**, showing the language picker and the "This install" facts.

Take them in both light and dark themes; the app follows the system, so the store should show it
can. `adb exec-out screencap -p > search.png` on a connected device is enough.

## What the listing deliberately does not claim

- No "AI", no "best", no "recommended": the catalogue ranks, it does not endorse, and the row pages
  say so.
- No user numbers, ratings or awards, because there are none to report.
- No mention of accounts, sync services or subscriptions: there are none.
