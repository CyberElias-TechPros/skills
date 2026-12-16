"""The container is a second opinion on vercel.json, and it has to agree with it.

A Dockerfile is what a host asks for when it cannot read a build command, so the image is the one
place where the security and cache policy is written twice. These tests fail when the two copies
drift: the headers come from vercel.json, the assets that may be cached forever come from
vercel.json, and the build comes from the same script Vercel runs.
"""
from __future__ import annotations

import json
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _read(*parts: str) -> str:
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as handle:
        return handle.read()


def _vercel() -> dict:
    return json.loads(_read("vercel.json"))


def _security_headers() -> dict[str, str]:
    """Every header key the deploy sets on every path, from the catch-all entry in vercel.json."""
    wanted = {"content-security-policy", "permissions-policy", "x-frame-options"}
    found: dict[str, str] = {}
    for rule in _vercel().get("headers", []):
        for header in rule.get("headers", []):
            if header["key"].lower() in wanted:
                found[header["key"]] = header["value"]
    return found


def _immutable_sources() -> set[str]:
    """The paths vercel.json promises a browser can cache forever."""
    paths: set[str] = set()
    for rule in _vercel().get("headers", []):
        for header in rule.get("headers", []):
            if header["key"] == "Cache-Control" and "immutable" in header["value"]:
                paths.add(rule["source"])
    return paths


class ContainerAgreesWithTheDeploy(unittest.TestCase):
    def setUp(self) -> None:
        self.caddy = _read("deploy", "container.Caddyfile")
        self.dockerfile = _read("Dockerfile")

    def test_the_container_carries_the_same_security_headers(self) -> None:
        headers = _security_headers()
        self.assertEqual(len(headers), 3, "vercel.json should set CSP, Permissions-Policy and X-Frame-Options")
        for key, value in headers.items():
            with self.subTest(header=key):
                self.assertIn(f'{key} "{value}"', self.caddy)

    def test_assets_cached_forever_on_vercel_are_cached_forever_here(self) -> None:
        sources = _immutable_sources()
        self.assertTrue(sources, "vercel.json should mark the stamped assets immutable")
        immutable_line = next(
            (line for line in self.caddy.splitlines() if line.strip().startswith("@immutable path")),
            "",
        )
        self.assertTrue(immutable_line, "the container should declare an @immutable matcher")
        for source in sorted(sources):
            with self.subTest(asset=source):
                self.assertIn(source, immutable_line)

    def test_pages_and_the_service_worker_are_not_cached(self) -> None:
        self.assertIn('header Cache-Control "no-cache"', self.caddy)
        self.assertIn("@sw path /sw.js", self.caddy)

    def test_it_serves_the_bundle_that_the_build_writes(self) -> None:
        self.assertIn("root * /srv/app/www", self.caddy)
        self.assertIn("try_files {path} {path}/ {path}/index.html", self.caddy)

    def test_it_listens_where_a_container_host_expects_it(self) -> None:
        self.assertIn(":{$PORT:8080}", self.caddy)
        self.assertIn("EXPOSE 8080", self.dockerfile)
        self.assertIn("ENV PORT=8080", self.dockerfile)


class TheImageIsBuiltFromTheRepository(unittest.TestCase):
    def setUp(self) -> None:
        self.dockerfile = _read("Dockerfile")

    def test_the_bundle_comes_from_the_same_script_vercel_runs(self) -> None:
        self.assertIn("RUN sh tools/vercel_build.sh", self.dockerfile)

    def test_the_generated_bundle_is_never_copied_from_a_machine(self) -> None:
        self.assertNotIn("COPY app/www", self.dockerfile)
        self.assertIn("COPY --from=bundle /src/app/www /srv/app/www", self.dockerfile)

    def test_the_server_config_comes_from_the_repository(self) -> None:
        self.assertIn("COPY deploy/container.Caddyfile /etc/caddy/Caddyfile", self.dockerfile)


class TheBuildContextKeepsWhatTheBuildReads(unittest.TestCase):
    def setUp(self) -> None:
        self.ignore = [
            line.strip()
            for line in _read(".dockerignore").splitlines()
            if line.strip() and not line.startswith("#")
        ]

    def test_no_input_of_the_build_is_ignored(self) -> None:
        for needed in ("app", "tools", "router", "directory", "sources", "docs", "app-planning"):
            with self.subTest(input=needed):
                self.assertNotIn(needed, self.ignore)
                self.assertNotIn(f"{needed}/", self.ignore)

    def test_the_repository_and_the_build_output_stay_out_of_the_image(self) -> None:
        self.assertIn(".git", self.ignore)
        self.assertIn("app/www", self.ignore)


if __name__ == "__main__":
    unittest.main()
