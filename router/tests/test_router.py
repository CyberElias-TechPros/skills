"""Offline tests for the router, the audit and the generated plugin.

    python3 -m unittest discover -s router/tests

No network, no API keys: everything here reads the committed CSV files. These tests are
about the promises the router makes — counts, determinism, honest emptiness, licence
filtering — not about the quality of any repository it lists.
"""
from __future__ import annotations

import glob
import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from router import audit as audit_mod  # noqa: E402
from router import mcp_server, report as report_mod, search as search_mod  # noqa: E402
from router.data import Catalogue, load  # noqa: E402


class CatalogueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat = load()

    def test_slot_and_entity_counts(self):
        self.assertEqual(len(self.cat.rows), 280)
        self.assertEqual(len({r.slug for r in self.cat.rows}), 267)
        self.assertEqual(len(self.cat.roles), 53)
        self.assertEqual(len(self.cat.matrix), 1060)

    def test_every_row_has_a_pack_and_packs_hold_twenty(self):
        for row in self.cat.rows:
            self.assertTrue(row.pack, f"{row.slug} has no pack")
        for code in self.cat.packs():
            if code == "AGENT":
                continue
            self.assertEqual(len(self.cat.pack(code)), 20, code)

    def test_verification_covers_every_row(self):
        missing = [r.slug for r in self.cat.rows if r.slug not in self.cat.verification]
        self.assertEqual(missing, [])

    def test_pack_order_is_curated_not_alphabetical(self):
        for code in self.cat.packs():
            names = [r.slug for r in self.cat.pack(code)]
            self.assertNotEqual(names, sorted(names), f"{code} looks auto-sorted")


class SearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat = load()

    def test_alias_sends_privacy_wording_to_the_privacy_pack(self):
        hits = search_mod.search(self.cat, "gdpr consent", limit=3)
        self.assertTrue(hits)
        self.assertEqual({self.cat.pack_of(h.row) for h in hits}, {"PRIV"})

    def test_permssive_filter_excludes_copyleft(self):
        hits = search_mod.search(self.cat, "security scanner", limit=10, licence="permissive")
        self.assertTrue(hits)
        for hit in hits:
            self.assertTrue(hit.row.permissive, hit.row.slug)

    def test_unknown_question_returns_nothing_rather_than_a_guess(self):
        self.assertEqual(search_mod.search(self.cat, "zzzq quuxblat frobnicate"), [])

    def test_results_are_deterministic_and_bounded(self):
        first = [h.row.slug for h in search_mod.search(self.cat, "kubernetes deploy", limit=4)]
        second = [h.row.slug for h in search_mod.search(self.cat, "kubernetes deploy", limit=4)]
        self.assertEqual(first, second)
        self.assertLessEqual(len(first), 4)

    def test_specific_word_beats_generic_domain_word(self):
        hits = search_mod.search(self.cat, "load testing", limit=3)
        names = " ".join(h.row.slug for h in hits)
        self.assertRegex(names, r"gatling|jmeter|locust|k6")

    def test_every_hit_carries_a_reason(self):
        for hit in search_mod.search(self.cat, "accessibility audit", limit=5):
            self.assertTrue(hit.why, hit.row.slug)


class RoleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat = load()

    def test_role_rows_stay_inside_its_primary_pack(self):
        rows = self.cat.role_rows("C9")
        self.assertEqual(len(rows), 20)
        self.assertEqual({self.cat.pack_of(r) for r in rows}, {"SEC"})

    def test_adjacent_pack_joins_only_when_asked(self):
        primary = {r.url for r in self.cat.role_rows("L1")}
        adjacent = {r.url for r in self.cat.role_rows("L1", include_adjacent=True)}
        self.assertTrue(primary < adjacent)

    def test_unknown_role_is_empty_not_an_error(self):
        self.assertEqual(self.cat.role_rows("ZZ9"), [])


class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat = load()

    def test_gaps_are_reported_as_gaps(self):
        result = audit_mod.run(self.cat, roles=["C9"])
        codes = {c.pack for c in result.gaps}
        self.assertNotIn("SEC", codes)
        self.assertIn("A11Y", codes)
        self.assertEqual(len(result.coverage) - len(result.gaps), 2)  # SEC as primary, PRIV as adjacent

    def test_unknown_ids_are_named(self):
        result = audit_mod.run(self.cat, roles=["ZZ9"], areas=["Q99"])
        self.assertEqual(result.unknown_roles, ["ZZ9"])
        self.assertEqual(result.unknown_areas, ["Q99"])

    def test_every_scope_covers_the_whole_domain_list(self):
        result = audit_mod.run(self.cat)
        self.assertEqual(len(result.gaps), 0)  # every role engaged ⇒ every pack covered
        self.assertEqual(len(result.coverage), 13)

    def test_markdown_states_the_scope(self):
        text = audit_mod.render_markdown(audit_mod.run(self.cat, roles=["C9"]), self.cat)
        self.assertIn("Capability coverage audit", text)
        self.assertIn("uncovered", text)


class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat = load()

    def test_first_edition_says_so_instead_of_faking_a_diff(self):
        drift = report_mod.diff(self.cat, "1999-01-01")
        self.assertIsNone(drift.since)

    def test_stats_cover_thirteen_domains_and_the_agent_pack(self):
        packs = {s["pack"] for s in report_mod.domain_stats(self.cat)}
        self.assertEqual(len(packs), 14)
        self.assertIn("AGENT", packs)

    def test_render_is_stable_and_names_its_limits(self):
        text = report_mod.render(self.cat)
        self.assertEqual(text, report_mod.render(self.cat))
        self.assertIn("cannot tell you", text)


class McpTests(unittest.TestCase):
    def test_handshake(self):
        response = mcp_server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        self.assertEqual(response["result"]["protocolVersion"], mcp_server.PROTOCOL)
        self.assertIn("tools", response["result"]["capabilities"])

    def test_notification_gets_no_response(self):
        self.assertIsNone(mcp_server.handle({"jsonrpc": "2.0", "method": "notifications/initialized"}))

    def test_tool_list_is_well_formed(self):
        tools = mcp_server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})["result"]["tools"]
        self.assertGreaterEqual(len(tools), 4)
        for tool in tools:
            self.assertIn("inputSchema", tool)
            self.assertEqual(tool["inputSchema"]["type"], "object")

    def test_tool_call_returns_text_content(self):
        response = mcp_server.handle({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {
            "name": "search_repositories", "arguments": {"query": "dependency scanning", "limit": 2}}})
        content = response["result"]["content"][0]
        self.assertEqual(content["type"], "text")
        self.assertFalse(response["result"]["isError"])
        json.loads(content["text"])  # must be valid JSON for the agent to parse

    def test_empty_answer_is_still_json(self):
        response = mcp_server.handle({"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {
            "name": "search_repositories", "arguments": {"query": "zzzq quuxblat frobnicate"}}})
        payload = json.loads(response["result"]["content"][0]["text"])
        self.assertEqual(payload["results"], [])
        self.assertIn("empty", payload)

    def test_plan_app_answers_with_a_digest(self):
        response = mcp_server.handle({"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {
            "name": "plan_app", "arguments": {"idea": "a marketplace where farmers sell produce to restaurants"}}})
        payload = json.loads(response["result"]["content"][0]["text"])
        self.assertFalse(response["result"]["isError"])
        self.assertEqual(payload["archetype"]["name"], "Two-sided marketplace")
        self.assertGreater(payload["counts"]["required"], 50)
        self.assertIn("unknowns", payload)

    def test_plan_app_markdown_and_json_formats(self):
        for fmt, needle in (("markdown", "# App plan"), ("json", "\"required\"")):
            with self.subTest(fmt=fmt):
                response = mcp_server.handle({"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {
                    "name": "plan_app", "arguments": {"idea": "a cli that lints terraform", "format": fmt}}})
                self.assertIn(needle, response["result"]["content"][0]["text"])

    def test_plan_app_rejects_a_bad_answer(self):
        response = mcp_server.handle({"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {
            "name": "plan_app", "arguments": {"idea": "a cli that lints terraform", "answers": {"scale": "huge"}}}})
        self.assertTrue(response["result"]["isError"])
        self.assertIn("thousands", response["result"]["content"][0]["text"])

    def test_compose_plan_writes_a_document_without_a_model(self):
        for fmt, needle in (("markdown", "# "), ("json", "\"sections\""), ("summary", "\"source\"")):
            with self.subTest(fmt=fmt):
                response = mcp_server.handle({"jsonrpc": "2.0", "id": 10, "method": "tools/call", "params": {
                    "name": "compose_plan",
                    "arguments": {"idea": "a marketplace where farmers sell produce to restaurants",
                                  "format": fmt, "use_model": False}}})
                self.assertFalse(response["result"]["isError"])
                self.assertIn(needle, response["result"]["content"][0]["text"])

    def test_compose_plan_is_honest_about_a_framework_draft(self):
        response = mcp_server.handle({"jsonrpc": "2.0", "id": 11, "method": "tools/call", "params": {
            "name": "compose_plan", "arguments": {"idea": "a cli that lints terraform", "use_model": False}}})
        text = response["result"]["content"][0]["text"]
        self.assertIn("framework draft", text)

    def test_compose_plan_rejects_a_bad_idea(self):
        response = mcp_server.handle({"jsonrpc": "2.0", "id": 12, "method": "tools/call", "params": {
            "name": "compose_plan", "arguments": {"idea": "app", "use_model": False}}})
        self.assertTrue(response["result"]["isError"])

    def test_unknown_method_is_an_error_not_a_crash(self):
        response = mcp_server.handle({"jsonrpc": "2.0", "id": 9, "method": "does/notexist"})
        self.assertEqual(response["error"]["code"], -32601)


class PackagedDataTests(unittest.TestCase):
    def test_packaged_copy_matches_the_directory(self):
        from router import sync_data
        self.assertEqual(sync_data.sync(check_only=True), 0)

    def test_plugin_is_regenerated(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import build_plugin
        self.assertEqual(build_plugin.build(check=True), 0)


class PluginSkillTests(unittest.TestCase):
    def test_every_pack_has_a_skill_with_valid_front_matter(self):
        paths = sorted(glob.glob(os.path.join(ROOT, "plugin", "skills", "*", "SKILL.md")))
        self.assertEqual(len(paths), 13)
        names = set()
        for path in paths:
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
            match = re.match(r"---\n(.*?)\n---\n", text, re.S)
            self.assertIsNotNone(match, path)
            keys = [line.split(":", 1)[0] for line in match.group(1).splitlines()]
            for required in ("name", "description", "license", "version"):
                self.assertIn(required, keys, path)
            name = re.search(r"^name: (.+)$", match.group(1), re.M).group(1)
            self.assertNotIn(name, names, f"duplicate skill name {name}")
            names.add(name)
            self.assertIn("Repository pack", text, path)
            self.assertIn("verified", text, path)

    def test_marketplace_points_at_the_plugin(self):
        path = os.path.join(ROOT, ".claude-plugin", "marketplace.json")
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
        self.assertEqual(data["plugins"][0]["source"], "./plugin")
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "plugin", ".claude-plugin", "plugin.json")))


if __name__ == "__main__":
    unittest.main()
