# Signing the Android app

The debug APK in the releases is signed with Android's debug key. That is correct for a device you
own and wrong for a store: an app installed from a store has to be signed with a key that stays the
same for every future update, and the debug key is regenerated on any machine that builds it.

This document is the release path. It needs three things this repository cannot provide for you: a
JDK 17, an Android SDK, and a keystore whose password only you know.

## 0. The target API level, first

Play refuses a new app or an update that does not target the required API level. Since
**2026-08-31** that is **Android 16 (API 36)** for phones and tablets, and the extension window closed
on 2026-11-01. The build here sets `compileSdkVersion = 36` and `targetSdkVersion = 36` in
`app/android/variables.gradle`, with AGP 8.9 and Gradle 8.11; the CI workflow installs the platform
before building.

Check it on the artifact, not in the source:

```console
$ aapt dump badging app/android/app/build/outputs/apk/release/app-release.apk | grep targetSdk
targetSdkVersion:'36'
```

Android 16 also changes behaviour the app has to survive: edge-to-edge drawing (no opt-out),
predictive back (the old back callback is not called), and large screens ignoring a portrait lock. Test
those on an API 36 device or emulator before the closed test, not after.

A second deadline is already scheduled: from **2027-02-01**, updates without 16 KB page-size support
are blocked. Re-check with `zipalign -c -P 16 -v 4 <apk>` after every Capacitor major upgrade.

## 1. Make the keystore, once

```console
$ keytool -genkeypair -v \
    -keystore app/android/release.keystore \
    -alias skills \
    -keyalg RSA -keysize 4096 -validity 10000 \
    -dname "CN=CyberElias TechPros, O=CyberElias TechPros, C=NG"
```

`keytool` asks for a password; use a long one and keep it somewhere you will still have in five
years. **If this file and its password are lost, nobody can update the app** — not you, not Google.
There is no recovery. Back the file up off the machine that made it.

Both the keystore and its properties file are in `.gitignore`, deliberately.

## 2. Tell Gradle about it

```console
$ cp app/android/keystore.properties.example app/android/keystore.properties
$ $EDITOR app/android/keystore.properties     # storeFile, storePassword, keyAlias, keyPassword
```

Or keep it out of the working tree entirely and use the environment instead — `app/android/app/build.gradle`
reads either:

| Variable | Value |
|---|---|
| `SKILLS_KEYSTORE` | path to the keystore, relative to `app/android` |
| `SKILLS_KEYSTORE_PASSWORD` | the store password |
| `SKILLS_KEY_ALIAS` | the key alias (`skills` above) |
| `SKILLS_KEY_PASSWORD` | the key password |

With neither configured, `assembleRelease` still runs but warns and produces an unsigned APK — and
`sh tools/build_apk.sh release` refuses to pretend otherwise: it falls back to a debug build and says
so on stderr.

## 3. Build

```console
$ sh tools/build_apk.sh release
```

That builds the web bundle, syncs it into the Capacitor project, and runs `assembleRelease` and
`bundleRelease`. The artifacts land in:

| File | Where it goes |
|---|---|
| `app/android/app/build/outputs/bundle/release/app-release.aab` | Google Play upload |
| `app/android/app/build/outputs/apk/release/app-release.apk` | sideloading, F-Droid, direct download |

## 4. In CI, without the file ever being in git

`.github/workflows/android.yml` has a `signed` job that runs only when the secrets exist:

| Secret | How to make it |
|---|---|
| `SKILLS_KEYSTORE_BASE64` | `base64 -w0 app/android/release.keystore` |
| `SKILLS_KEYSTORE_PASSWORD` | the store password |
| `SKILLS_KEY_ALIAS` | `skills` |
| `SKILLS_KEY_PASSWORD` | the key password |

The job decodes the keystore to `app/android/release.keystore` (gitignored), builds, and then runs
`apksigner verify --print-certs` on the result: a build that is not actually signed fails there
rather than at upload. Artifacts stay on the run for 30 days.

Without the secrets the job prints a notice and passes, so forks and pull requests stay green.

## 5. Before every upload

1. `versionCode` and `versionName` in `app/android/app/build.gradle` — Play refuses a `versionCode` it
   has already seen. Both are bumped by hand because they are a release decision, not a build one.
2. `python3 tools/build_app.py --check` — a stale bundle must not ship.
3. The listing texts in `store/listing/` — the "What's new" file has to mention *this* version.
4. `apksigner verify --print-certs` on the APK: the certificate should be the one from step 1, and
   should be the same certificate as the previous upload.

## What is still not automated, and why

- **Uploading to Play** is not scripted. It needs a Play Console service account with the *Play
  Developer API* enabled and the app created by hand once; inventing a fastlane lane that cannot be
  tested here would be a claim rather than a feature. `store/listing/` holds the texts, which is the
  part that can be prepared honestly.
- **Screenshots** are not generated. The app's real screens can only be captured on a device or an
  emulator; a hand-drawn mock in the listing would misrepresent the product. `store/listing/README.md`
  lists the exact shots to take.
