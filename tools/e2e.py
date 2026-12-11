"""One real run against a running server: account in, plan out, review, ask, skills, share, leave.

Not a unit test — it needs `python3 -m planner serve` on a port and it creates a throwaway account.
It is the check that the whole loop still works when every part is real:

    python3 -m planner serve --port 8090 &
    python3 tools/e2e.py --base http://127.0.0.1:8090

One line per step; it exits non-zero at the first disagreement, so it can gate a release.
"""
from __future__ import annotations

import argparse
import http.cookiejar
import json
import sys
import time
import urllib.error
import urllib.request
import uuid

BASE = "http://127.0.0.1:8090"
OPENER = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
STEPS: list[str] = []


def report(message: str) -> None:
    STEPS.append(message)
    print(message, flush=True)


def call(method: str, path: str, body=None):
    request = urllib.request.Request(
        BASE + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"content-type": "application/json"})
    try:
        with OPENER.open(request, timeout=60) as response:
            raw = response.read()
            kind = response.headers.get("content-type", "")
            return response.status, (json.loads(raw) if raw and "json" in kind else raw), response.headers
    except urllib.error.HTTPError as error:
        raw = error.read()
        kind = error.headers.get("content-type", "")
        return error.code, (json.loads(raw) if raw and "json" in kind else raw), error.headers


def run() -> None:
    email = f"e2e-{uuid.uuid4().hex[:8]}@example.com"
    status, _, _ = call("POST", "/api/auth/register", {"email": email, "password": "correct horse battery"})
    assert status == 200, status
    report("account created")

    status, project, _ = call("POST", "/api/projects", {
        "idea": "a marketplace where farmers sell produce to restaurants, with delivery and payments"})
    assert status == 200, project
    project_id = project["project"]["id"]

    status, job, _ = call("POST", f"/api/projects/{project_id}?action=generate",
                          {"answers": {}, "use_model": False})
    assert status == 200, job
    for _ in range(240):
        status, state, _ = call("GET", f"/api/jobs/{job['job']['id']}")
        if state["job"]["status"] in ("done", "failed", "error"):
            break
        time.sleep(0.25)
    assert state["job"]["status"] == "done", state["job"]
    version_id = state["job"]["version_id"]
    report("plan generated: " + str(state["job"].get("detail")))

    status, version, _ = call("GET", f"/api/versions/{version_id}")
    sections = len([key for key, value in version["composed"].items() if value])
    assert sections == 12, sections
    report(f"version read: {sections} sections, {version['plan']['counts']['required']} required areas")

    status, template, _ = call("GET", f"/api/versions/{version_id}/review?template=1")
    status, reviewed, _ = call("POST", f"/api/versions/{version_id}/review", {"register": template["register"]})
    assert status == 200, reviewed
    assert reviewed["review"]["summary"]["blocked"] >= 1, reviewed["review"]["summary"]
    report(f"review: {reviewed['review']['summary']['blocked']} items blocked, as a template should be")

    status, answer, _ = call("POST", f"/api/versions/{version_id}/ask",
                             {"question": "what evidence closes privacy?"})
    assert status == 200 and answer["passages"], answer
    report("ask cites " + answer["passages"][0]["source"])

    status, skills, _ = call("GET", f"/api/versions/{version_id}/skills")
    assert status == 200 and skills["skills"], skills
    report("skills for this plan: " + ", ".join(skill["id"] for skill in skills["skills"]))

    status, path, _ = call("POST", "/api/skills/plan",
                           {"background": "non-technical", "goal": "automate", "hours": 6})
    assert status == 200, path
    weeks = path["path"]["hours"] / path["path"]["hours_per_week"]
    assert path["path"]["weeks"] == -(-path["path"]["hours"] // path["path"]["hours_per_week"]), weeks
    report(f"public skill path: {path['path']['weeks']} weeks, {path['path']['hours']} hours, no account")

    status, share, _ = call("POST", f"/api/versions/{version_id}/share", {"signoff": True})
    assert status == 200 and share["share"]["expires_at"], share
    token = share["share"]["token"]
    report("review link expires " + share["share"]["expires_at"])

    status, signed, _ = call("POST", f"/api/share/{token}/signoff",
                             {"name": "Ada Lovelace", "role": "CTO", "decision": "approve",
                              "email": "ada@example.com"})
    assert status == 200 and signed["signoff"]["email"] == "ada@example.com", signed
    report("sign-off recorded with the address behind it")

    status, digest, _ = call("GET", f"/api/versions/{version_id}/digest")
    assert status == 200 and digest["digest"]["summary"]["signoffs"] >= 1, digest
    report("digest sees the signature")

    status, exported, headers = call("GET", "/api/account/export")
    assert status == 200 and exported["projects"], exported
    assert "attachment" in (headers.get("Content-Disposition") or ""), dict(headers)
    report(f"export: {len(exported['projects'])} project(s), {len(exported['versions'])} version(s), as a download")

    status, deleted, _ = call("DELETE", "/api/account", {"password": "correct horse battery"})
    assert status == 200 and deleted.get("deleted"), deleted
    report("account deleted, with its password")

    status, _, _ = call("GET", "/s/" + token)
    assert status == 404, status
    report("the deleted account's review link no longer resolves")
    report(f"{len(STEPS)} steps, no disagreement")


def main(argv: list[str]) -> int:
    global BASE
    parser = argparse.ArgumentParser(description="run the whole product loop against a live server")
    parser.add_argument("--base", default=BASE)
    BASE = parser.parse_args(argv).base.rstrip("/")
    run()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
