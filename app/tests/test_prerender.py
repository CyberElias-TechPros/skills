"""The generated pages have to be pages a crawler can use, not stubs with a title.

Everything here is a property of the built bundle, which is what gets deployed:

    python3 -m unittest discover -s app/tests -t .
"""
from __future__ import annotations

import json
import os
import re
import sys
import unittest
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WWW = os.path.join(ROOT, "app", "www")
sys.path.insert(0, ROOT)

from tools import legal, prerender  # noqa: E402

with open(os.path.join(ROOT, "app", "data", "catalogue.json"), encoding="utf-8") as handle:
    CATALOGUE = json.load(handle)

PERSONAL = {"more", "audit", "compare", "saved", "search"}


def pages() -> dict[str, str]:
    found: dict[str, str] = {}
    for root, _dirs, names in os.walk(WWW):
        for name in names:
            if not name.endswith(".html"):
                continue
            path = os.path.join(root, name)
            rel = os.path.relpath(path, WWW).replace(os.sep, "/")
            with open(path, encoding="utf-8") as handle:
                found[rel] = handle.read()
    return found


class Page(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.titles: list[str] = []
        self.metas: list[dict[str, str]] = []
        self.links: list[dict[str, str]] = []
        self.scripts: list[dict[str, str]] = []
        self.jsonld: list[dict] = []
        self.h1: list[str] = []
        self.h2: list[str] = []
        self._capture = None
        self._buffer: list[str] = []
        self.depth = 0

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag in {"div", "main"}:
            self.depth += 1
        if tag == "meta":
            self.metas.append(attributes)
        elif tag == "link":
            self.links.append(attributes)
        elif tag == "script":
            self.scripts.append(attributes)
        elif tag in {"h1", "h2"}:
            self._capture = tag
            self._buffer = []

    def handle_endtag(self, tag):
        if tag in {"div", "main"}:
            self.depth -= 1
        if tag == self._capture:
            text = " ".join("".join(self._buffer).split())
            (self.h1 if tag == "h1" else self.h2).append(text)
            self._capture = None

    def handle_data(self, data):
        if self._capture:
            self._buffer.append(data)
        if self.get_starttag_text() and self.get_starttag_text().startswith("<title>"):
            self.titles.append(" ".join(data.split()))


class PrerenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not os.path.isdir(WWW) or not os.path.isfile(os.path.join(WWW, "index.html")):
            raise unittest.SkipTest("app/www has not been built: run python3 tools/build_app.py")
        cls.pages = pages()
        cls.parsed = {name: Page() for name in cls.pages}
        for name, parsed in cls.parsed.items():
            parsed.feed(cls.pages[name])
            parsed.jsonld = [json.loads(block) for block in re.findall(
                r'<script type="application/ld\+json">(.*?)</script>', cls.pages[name], re.S)]
        # Every path the bundle actually serves.
        cls.paths = set()
        for name in cls.pages:
            slug = name[: -len("index.html")] if name.endswith("index.html") else name
            cls.paths.add("/" + slug)
        for name in os.listdir(WWW):
            if os.path.isfile(os.path.join(WWW, name)):
                cls.paths.add("/" + name)

    def test_one_page_per_row_pack_role_and_area(self):
        slugs = {row["s"] for row in CATALOGUE["rows"]}
        self.assertEqual(len([n for n in self.pages if n.startswith("repo/")]), len(slugs))
        self.assertEqual(len([n for n in self.pages if n.startswith("pack/")]), len(CATALOGUE["packs"]))
        self.assertEqual(len([n for n in self.pages if n.startswith("role/")]), len(CATALOGUE["roles"]))
        self.assertEqual(len([n for n in self.pages if n.startswith("area/")]), len(CATALOGUE["areas"]))
        self.assertEqual(len(self.pages), len(slugs) + len(CATALOGUE["packs"]) + len(CATALOGUE["roles"])
                         + len(CATALOGUE["areas"]) + len(prerender.VIEWS) + 1
                         + len(legal.PAGES) + 1)  # 404.html belongs to no view

    def test_every_page_has_its_own_title_and_description(self):
        titles: dict[str, str] = {}
        for name, page in self.parsed.items():
            match = re.search(r"<title>(.*?)</title>", self.pages[name], re.S)
            self.assertIsNotNone(match, name)
            title = match.group(1).strip()
            self.assertTrue(title, name)
            self.assertLessEqual(len(title), 90, f"{name}: {title}")
            self.assertNotIn(title, titles, f"{name} and {titles.get(title)} share a title")
            titles[title] = name
            description = [m for m in page.metas if m.get("name") == "description"]
            self.assertEqual(len(description), 1, name)
            text = description[0].get("content", "")
            self.assertTrue(text, name)
            self.assertLessEqual(len(text), 160, f"{name}: {len(text)} chars")

    def test_every_page_declares_its_canonical_path(self):
        for name, page in self.parsed.items():
            canonical = [link for link in page.links if link.get("rel") == "canonical"]
            self.assertEqual(len(canonical), 1, name)
            expected = "/" + (name[: -len("index.html")] if name.endswith("index.html") else name)
            self.assertEqual(canonical[0]["href"], expected, name)

    def test_only_the_personal_views_are_noindex(self):
        for name, page in self.parsed.items():
            robots = [m for m in page.metas if m.get("name") == "robots"]
            self.assertEqual(len(robots), 1, f"{name} must state its indexing policy exactly once")
            content = robots[0]["content"]
            personal = name.split("/")[0] in PERSONAL and name.count("/") == 1
            error_page = name == "404.html"   # an error page is deliberately not indexed
            if personal or error_page:
                self.assertIn("noindex", content, name)
            else:
                self.assertIn("index", content, name)
                self.assertNotIn("noindex", content, name)
                # Without this, a crawler may only take the small thumbnail and the short snippet.
                self.assertIn("max-image-preview:large", content, name)
                self.assertIn("max-snippet:-1", content, name)

    def test_structured_data_parses_and_is_scoped(self):
        kinds = set()
        for name in self.pages:
            if name == "404.html":
                continue  # an error page carries no claims for a crawler to read
            blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.pages[name], re.S)
            self.assertTrue(blocks, name)
            for block in blocks:
                parsed = json.loads(block)
                self.assertEqual(parsed.get("@context"), "https://schema.org", name)
                kinds.add(parsed.get("@type"))
        self.assertTrue({"BreadcrumbList", "SoftwareSourceCode", "WebSite", "ItemList"} <= kinds, kinds)

    def test_a_row_page_states_the_facts_not_just_the_name(self):
        row = CATALOGUE["rows"][0]
        html = self.pages[f'repo/{row["s"]}/index.html']
        for fact in (row["s"], row["l"], row["m"], row["v"], f'Q{row["q"]}'):
            self.assertIn(fact, html, f'{row["s"]}: {fact} missing')
        self.assertIn(f'href="{prerender.slug_path("pack", row["p"])}"', html)
        self.assertIn('rel="noopener noreferrer"', html)

    def test_the_pre_boot_page_has_a_heading_and_real_text(self):
        for name, page in self.parsed.items():
            self.assertTrue(page.h1 or page.h2, f"{name} has no heading")
            text = re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", self.pages[name], flags=re.S))
            self.assertGreater(len(text.split()), 40, f"{name} is too thin to index")

    def test_every_internal_link_points_at_a_file_that_exists(self):
        broken: list[str] = []
        for name, page in self.parsed.items():
            for link in page.links:
                href = link.get("href", "")
                if not href.startswith("/") or href.startswith("//"):
                    continue
                clean = href.split("?")[0].split("#")[0]
                if clean in self.paths:
                    continue
                static = clean.endswith((".css", ".js", ".png", ".svg", ".json", ".txt", ".webmanifest", ".xml"))
                if static and os.path.isfile(os.path.join(WWW, clean.lstrip("/"))):
                    continue
                broken.append(f"{name} → {href}")
        self.assertEqual(broken[:10], [], f"{len(broken)} broken internal links")

    def test_no_page_carries_an_inline_executable_script(self):
        for name in self.pages:
            for script in self.parsed[name].scripts:
                kind = script.get("type", "text/javascript")
                if kind == "application/ld+json":
                    continue
                self.assertEqual(kind, "module", name)
                self.assertTrue(script.get("src", "").startswith("/"), name)
                self.assertRegex(script["src"], r"\?v=[0-9a-f]{10}$", name)

    def test_assets_are_rooted_so_a_subdirectory_page_can_find_them(self):
        html = self.pages["repo/gatling/gatling/index.html"]
        self.assertIn('href="/styles.css?v=', html)
        self.assertNotIn('href="./styles.css', html)

    def test_the_app_can_be_served_from_inside_a_directory(self):
        """Pages live in directories now, so a relative fetch would look in the wrong place."""
        with open(os.path.join(WWW, "app.js"), encoding="utf-8") as handle:
            app_js = handle.read()
        self.assertIn("new URL('data/catalogue.json', ROOT)", app_js)
        self.assertIn("new URL('data/version.txt', ROOT)", app_js)
        self.assertIn("new URL('sw.js', ROOT)", app_js)
        self.assertNotIn("fetch('./data/", app_js)
        self.assertNotIn("register('./sw.js'", app_js)

    def test_robots_and_sitemap(self):
        with open(os.path.join(WWW, "robots.txt"), encoding="utf-8") as handle:
            robots = handle.read()
        self.assertIn("User-agent: *", robots)
        self.assertIn("Allow: /", robots)
        self.assertIn("Disallow: /search", robots)
        self.assertNotIn("Sitemap:", robots, "no base URL is configured, so no sitemap is claimed")

        base = "https://example.test"
        self.assertIn(f"Sitemap: {base}/sitemap.xml", prerender.robots(base).decode())
        self.assertIsNone(prerender.sitemap(CATALOGUE, ""))
        xml = prerender.sitemap(CATALOGUE, base).decode()
        self.assertTrue(xml.startswith('<?xml version="1.0" encoding="UTF-8"?>'))
        for row in CATALOGUE["rows"][:20]:
            self.assertIn(f"{base}/repo/{row['s']}/", xml)
        self.assertIn(f"<lastmod>{CATALOGUE['generated']}</lastmod>", xml)
        self.assertNotIn("/search", xml)

    def test_a_configured_origin_makes_canonicals_and_share_cards_absolute(self):
        base = "https://example.test"
        shell = self.pages["repo/gatling/gatling/index.html"]
        generated = prerender.pages(CATALOGUE, shell, base)
        home = generated["index.html"].decode()
        self.assertIn(f'<meta property="og:url" content="{base}/">', home)
        self.assertIn(f'<meta property="og:image" content="{base}/icons/icon-512.png">', home)
        self.assertIn(f'<link rel="canonical" href="{base}/">', home)
        row = generated["repo/gatling/gatling/index.html"].decode()
        self.assertIn(f'<link rel="canonical" href="{base}/repo/gatling/gatling/">', row)

    def test_the_public_origin_is_baked_in_only_when_one_is_configured(self):
        with open(os.path.join(ROOT, "app", "index.html"), encoding="utf-8") as handle:
            shell = handle.read()
        self.assertNotIn("site-origin", prerender.site_origin(shell, ""))
        marked = prerender.site_origin(shell, "https://example.test/")
        self.assertIn('<meta name="site-origin" content="https://example.test">', marked)
        self.assertIn('<meta name="description"', marked, "the insertion must not eat the meta after it")

    def test_every_legal_page_is_a_readable_document(self):
        for slug, _nav, title, _description, source in legal.PAGES:
            name = f"{slug}/index.html"
            self.assertIn(name, self.pages, source)
            html = self.pages[name]
            self.assertNotIn("noindex", html, f"{name} must be indexable")
            self.assertIn(f'<link rel="canonical" href="/{slug}/">', html)
            self.assertIn("<article class=\"card prose\">", html)
            self.assertGreaterEqual(html.count("<li>") + html.count("<p>"), 4, f"{name} is too thin")
            self.assertIn(f"<h2>{title}</h2>", html, f"{name} has no heading of its own")

    def test_the_privacy_page_describes_what_the_code_actually_does(self):
        page = self.pages["privacy/index.html"].lower()
        for claim in ("no analytics", "localstorage", "pbkdf2", "stripe", "session cookie", "ndpa"):
            self.assertIn(claim, page, claim)
        self.assertIn("delete the account", page)

    def test_terms_name_the_refund_policy_and_the_contact(self):
        page = self.pages["terms/index.html"]
        self.assertIn('href="/refunds/"', page)
        self.assertIn("mailto:support@your-domain.example", page)

    def test_security_txt_is_only_claimed_when_there_is_an_origin(self):
        self.assertIsNone(legal.security_txt(""))
        text = legal.security_txt("https://example.test").decode()
        self.assertIn("Contact: mailto:security@example.test", text)
        self.assertIn("Canonical: https://example.test/.well-known/security.txt", text)
        self.assertRegex(text, r"Expires: \d{4}-\d{2}-\d{2}T")

    def test_the_sitemap_includes_the_legal_pages_it_publishes(self):
        base = "https://example.test"
        xml = prerender.sitemap(CATALOGUE, base, legal.PATHS).decode()
        for path in legal.PATHS:
            self.assertIn(f"<loc>{base}{path}</loc>", xml)
        expected = (len({row["s"] for row in CATALOGUE["rows"]}) + len(CATALOGUE["packs"])
                    + len(CATALOGUE["roles"]) + len(CATALOGUE["areas"])
                    + 5  # catalogue, packs, roles, plan, about
                    + len(legal.PATHS) + 1)  # the FAQ
        self.assertEqual(xml.count("<loc>"), expected)

    def test_the_host_has_a_404_that_belongs_to_the_app(self):
        page = self.pages["404.html"]
        self.assertIn("noindex", page)
        self.assertIn("That page is not in the catalogue", page)
        self.assertIn('href="/packs/"', page)
        self.assertIn('href="/plan/"', page)

    def test_every_page_names_itself_and_its_publisher_in_structured_data(self):
        for name, page in self.parsed.items():
            self.assertTrue(page.jsonld, f"{name} has no structured data")
            page_nodes = [node for node in page.jsonld if node.get("@type") == "WebPage"]
            self.assertEqual(len(page_nodes), 1, name)
            node = page_nodes[0]
            self.assertEqual(node["name"], " ".join(page.titles).strip(), name)
            self.assertTrue(node["description"], name)
            self.assertEqual(node["publisher"]["name"], "Skills Directory", name)
            self.assertEqual(node["isPartOf"]["name"], "Skills Directory", name)

    def test_the_home_page_offers_the_search_it_actually_has(self):
        home = self.parsed["index.html"]
        site = [node for node in home.jsonld if node.get("@type") == "WebSite"]
        self.assertEqual(len(site), 1)
        action = site[0]["potentialAction"]
        self.assertEqual(action["@type"], "SearchAction")
        self.assertIn("{search_term_string}", action["target"]["urlTemplate"])
        self.assertEqual(action["query-input"], "required name=search_term_string")

    def test_the_faq_page_shows_every_answer_it_claims(self):
        page = self.parsed["faq/index.html"]
        faq = [node for node in page.jsonld if node.get("@type") == "FAQPage"]
        self.assertEqual(len(faq), 1)
        entries = faq[0]["mainEntity"]
        self.assertGreaterEqual(len(entries), 10)
        visible = re.sub(r"<[^>]+>", " ", self.pages["faq/index.html"])
        visible = " ".join(visible.split())
        for entry in entries:
            self.assertEqual(entry["@type"], "Question")
            self.assertIn(" ".join(entry["name"].split()), visible)
            self.assertIn(" ".join(entry["acceptedAnswer"]["text"].split()), visible,
                          f'invisible answer: {entry["name"]}')

    def test_llms_txt_states_the_site_and_links_every_pack(self):
        with open(os.path.join(WWW, "llms.txt"), encoding="utf-8") as handle:
            text = handle.read()
        self.assertTrue(text.startswith("# Skills Directory"))
        self.assertIn("catalogue.json", text)
        self.assertIn("CC BY 4.0", text)
        self.assertIn("verified", text.lower())
        for pack in CATALOGUE["packs"]:
            self.assertIn(f'/pack/{pack["code"]}/', text, pack["code"])
        for role in CATALOGUE["roles"]:
            self.assertIn(f'/role/{role["id"]}/', text, role["id"])

    def test_llms_txt_does_not_link_files_the_build_did_not_write(self):
        with open(os.path.join(WWW, "llms.txt"), encoding="utf-8") as handle:
            text = handle.read()
        self.assertNotIn("](/sitemap.xml)", text, "no base URL, so no sitemap exists to link")
        self.assertNotIn("](/feed.xml)", text)
        with_base = prerender.llms(CATALOGUE, "https://example.test").decode()
        self.assertIn("(https://example.test/sitemap.xml)", with_base)
        self.assertIn("(https://example.test/feed.xml)", with_base)
        self.assertIn("(https://example.test/role/A1/)", with_base)
        full = prerender.llms_full(CATALOGUE, "https://example.test").decode()
        self.assertIn("URL: https://example.test/repo/", full)

    def test_llms_full_txt_holds_every_row_with_its_facts(self):
        with open(os.path.join(WWW, "llms-full.txt"), encoding="utf-8") as handle:
            text = handle.read()
        for row in CATALOGUE["rows"][:12]:
            self.assertIn(f'## {row["s"]}', text)
            self.assertIn(f'Licence: {row["l"]} ({row["lc"]})', text)
            self.assertIn(row["u"], text)
        self.assertIn("## Planning areas", text)

    def test_the_atom_feed_is_well_formed_and_dated(self):
        base = "https://example.test"
        self.assertIsNone(prerender.feed(CATALOGUE, ""), "an entry id must be an IRI")
        import xml.etree.ElementTree as ElementTree
        root = ElementTree.fromstring(prerender.feed(CATALOGUE, base, limit=20))
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        self.assertEqual(root.tag, f'{{{ns["atom"]}}}feed')
        entries = root.findall("atom:entry", ns)
        self.assertEqual(len(entries), 20)
        for entry in entries:
            self.assertTrue(entry.find("atom:id", ns).text.startswith(base + "/repo/"))
            self.assertRegex(entry.find("atom:updated", ns).text, r"^\d{4}-\d{2}-\d{2}T")

    def test_a_row_page_gives_guidance_a_person_can_act_on(self):
        rows = {row["s"]: row for row in CATALOGUE["rows"]}
        for slug in ('gatling/gatling', 'cookiy-ai/user-research-skill'):
            with self.subTest(slug=slug):
                html = self.pages[f"repo/{slug}/index.html"]
                self.assertIn("Use it when", html)
                self.assertIn("Think twice when", html)
                self.assertIn("Cite this row", html)
                self.assertIn("At a glance", html)
                self.assertIn('href="/faq/"', html, "the row should lead to the questions page")
                related = set(re.findall(r'href="/repo/([^/]+/[^/]+)/"', html))
                related.discard(rows[slug]["s"])  # the citation and breadcrumb link to this row
                self.assertGreaterEqual(len(related), 4, "a row must link to its neighbours")
                text = re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", html, flags=re.S)
                self.assertGreaterEqual(len(text.split()), 180, f"{slug} is too thin to answer anything")

    def test_robots_txt_welcomes_answer_engines_and_names_llms_txt(self):
        with open(os.path.join(WWW, "robots.txt"), encoding="utf-8") as handle:
            robots = handle.read()
        for agent in ("GPTBot", "ClaudeBot", "PerplexityBot", "Google-Extended", "CCBot"):
            self.assertIn(f"User-agent: {agent}", robots)
        self.assertIn("/llms.txt", robots)
        self.assertIn("Disallow: /search", robots)

    def test_the_home_page_lists_the_packs_so_the_crawl_has_a_root(self):
        home = self.pages["index.html"]
        for pack in CATALOGUE["packs"]:
            self.assertIn(prerender.slug_path("pack", pack["code"]), home, pack["code"])


if __name__ == "__main__":
    unittest.main()
