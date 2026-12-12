#!/bin/sh
# Build the Android app. Signed when a keystore is configured, debug otherwise, and it says which.
#
#   sh tools/build_apk.sh              # debug APK, installable on your own device
#   sh tools/build_apk.sh release      # signed APK + AAB, needs app/android/keystore.properties
#                                      # (or SKILLS_KEYSTORE and friends in the environment)
set -eu

mode="${1:-debug}"
root="$(cd "$(dirname "$0")/.." && pwd)"
android="$root/app/android"

case "$mode" in
  debug|release) ;;
  *) echo "usage: sh tools/build_apk.sh [debug|release]" >&2; exit 2 ;;
esac

command -v java >/dev/null 2>&1 || {
  echo "No JDK on PATH. Install JDK 17 (or set JAVA_HOME) — the Android Gradle plugin needs it." >&2
  exit 1
}

echo "==> web bundle"
python3 "$root/tools/build_app.py"

if [ ! -d "$android/node_modules" ] && [ -d "$root/app/node_modules" ]; then
  : # capacitor is resolved from app/node_modules, which is where npm ci put it
fi

echo "==> capacitor sync"
(cd "$root/app" && npx --no-install cap sync android)

if [ "$mode" = "release" ]; then
  if [ -f "$android/keystore.properties" ]; then
    echo "==> signing with app/android/keystore.properties"
  elif [ -n "${SKILLS_KEYSTORE:-}" ] && [ -n "${SKILLS_KEYSTORE_PASSWORD:-}" ]; then
    echo "==> signing with the keystore in the environment"
  else
    echo "No keystore configured. Create app/android/keystore.properties (see" >&2
    echo "app/android/keystore.properties.example) or export SKILLS_KEYSTORE," >&2
    echo "SKILLS_KEYSTORE_PASSWORD, SKILLS_KEY_ALIAS and SKILLS_KEY_PASSWORD." >&2
    echo "docs/APK-RELEASE.md walks through making the key. Falling back to debug." >&2
    mode=debug
  fi
fi

case "$mode" in
  debug) task=assembleDebug ;;
  release) task=assembleRelease ;;
esac

echo "==> gradle $task"
(cd "$android" && chmod +x gradlew && ./gradlew "$task" --no-daemon)
[ "$mode" = "release" ] && (cd "$android" && ./gradlew bundleRelease --no-daemon)

out="$android/app/build/outputs"
echo
echo "Artifacts under $out:"
find "$out" -name '*.apk' -o -name '*.aab' | sed 's/^/  /'
if [ "$mode" = "debug" ]; then
  echo
  echo "This APK is signed with the debug key: fine for a device you own, not for a store."
  echo "Run 'sh tools/build_apk.sh release' with a keystore to produce an uploadable build."
fi
