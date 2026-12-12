#!/bin/sh
# Vercel has no checkout of app/www: it is a build directory, and .gitignore keeps it out of the
# repository. So the host has to build it, and fail loudly if it cannot, rather than publish an
# empty site that looks like a 404 bug.
#
#   sh tools/vercel_build.sh      # writes app/www from app/ + the CSVs
set -eu

if command -v python3 >/dev/null 2>&1; then PY=python3; else PY=python; fi
echo "bundle: using $($PY --version 2>&1)"

$PY tools/build_app.py

if [ ! -f app/www/index.html ]; then
  echo "bundle: app/www/index.html is missing — the deploy would have been empty" >&2
  exit 1
fi
echo "bundle: $(find app/www -type f | wc -l | tr -d ' ') files, $(du -sk app/www | cut -f1) KB"
