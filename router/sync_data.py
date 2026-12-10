"""Copy the live catalogue into the package, so a pip install works offline.

Run after `python3 directory/verify.py && python3 directory/build.py`:

    python3 -m router.sync_data

`skillrouter doctor` fails if this copy has drifted from `directory/`.
"""
from __future__ import annotations

import filecmp
import os
import shutil
import sys

from .data import PACKAGE, REPO

FILES = [
    ("directory/registry.csv", "registry.csv"),
    ("directory/verification.csv", "verification.csv"),
    ("directory/roles/roles.csv", "roles.csv"),
    ("directory/roles/assignment-matrix.csv", "assignment-matrix.csv"),
    ("app-planning/roles/ownership.csv", "ownership.csv"),
]


def target_dir() -> str:
    return os.path.join(PACKAGE, "data")


def sync(check_only: bool = False) -> int:
    out = target_dir()
    if not check_only:
        os.makedirs(out, exist_ok=True)
    stale, missing = [], []
    for source, name in FILES:
        src = os.path.join(REPO, source)
        dst = os.path.join(out, name)
        if not os.path.isfile(src):
            missing.append(source)
            continue
        if check_only:
            if not os.path.isfile(dst) or not filecmp.cmp(src, dst, shallow=False):
                stale.append(name)
        else:
            shutil.copyfile(src, dst)
    if missing:
        print("missing source: " + ", ".join(missing), file=sys.stderr)
    if check_only:
        if stale:
            print("packaged data is stale: " + ", ".join(stale), file=sys.stderr)
            return 1
        print(f"packaged data matches directory/ ({len(FILES)} files)")
        return 0
    print(f"copied {len(FILES) - len(missing)} file(s) into {out}")
    return 0 if not missing else 1


if __name__ == "__main__":
    raise SystemExit(sync(check_only="--check" in sys.argv))
