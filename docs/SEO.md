# Search engines, answer engines and AI crawlers

The app is a single-page application: it renders in the browser from a JSON catalogue. That is what
makes it work offline, and it is also why, on its own, it would be invisible — a hash route is not a
URL, and an empty shell is not an answer.

`example.com/#/repo/gatling/gatling` is `example.com/` to a crawler and to every chat app that tries to
preview a link. So the build writes real documents, and alongside them the files that answer engines
and AI crawlers read directly.

## What the build produces

`python3 tools/build_app.py` writes **423 HTML documents** and the machine-readable files below into
`app/www`:

| Path | Count | What it says |
|---|---|---|
| `/` | 1 | Counts, a plain answer to "what is this", the fourteen packs, links to everything |
| `/repo/<owner>/<name>/` | 267 | An at-a-glance answer, licence class, state, quality, verified date, description, when to use it and when not to, related rows, a citation line, the areas it serves, GitHub link |
| `/pack/<CODE>/` | 14 | An intro, then the twenty rows with licence, state and date |
| `/role/<ID>/` | 53 | What the role opens first, "start with", primary and adjacent packs |
| `/area/<ID>/` | 72 | Purpose, requirement, acceptance, risks, evidence, lifecycle, accountable role, sibling areas |
| `/packs/`, `/roles/`, `/plan/`, `/about/` | 4 | Indexable lists and the limits |
| `/faq/` | 1 | Eleven questions answered from the catalogue's own data, with `FAQPage` markup that matches the visible text |
| `/more/`, `/audit/`, `/compare/`, `/saved/`, `/search/` | 5 | Exist so a deep link never 404s; `noindex` |
| `/privacy/`, `/terms/`, `/refunds/`, `/accessibility/`, `/licences/` | 5 | Generated from `docs/legal/` |
| `llms.txt`, `llms-full.txt` | 2 | The catalogue stated for answer engines; every row in plain text |
| `sitemap.xml`, `feed.xml` | 2 | Every indexable path with real `lastmod` dates; the newest verified rows as Atom |
| `robots.txt`, `.well-known/security.txt` | 2 | Crawl policy that welcomes AI agents; security contact |

Every page carries, in its own markup (no JavaScript needed): a unique `<title>` of 60 characters or
fewer, a description of 70–160 characters, a `<link rel="canonical">`, a robots meta that asks for
large image previews and full snippets, Open Graph and Twitter tags, navigation, one heading, and the
facts as text.

## Structured data, by page

| Page | Types |
|---|---|
| Every page | `WebPage` (name, description, language, `dateModified`, publisher → Organization, `isPartOf` → WebSite) |
| Home | `WebSite` with a real `SearchAction` (`/?q={search_term_string}` — the app reads that parameter), publisher with `sameAs`, `ItemList` of the packs |
| A row | `SoftwareSourceCode` (`codeRepository`, `license`, `dateModified`, author, `isPartOf` → the pack), `BreadcrumbList` |
| A pack | `ItemList`, `CollectionPage`, `BreadcrumbList` |
| A role | `ItemList` of its repositories, `BreadcrumbList` |
| An area | `DefinedTerm` in the plan's term set, `BreadcrumbList` |
| FAQ | `FAQPage` whose answers are the page's own text, `BreadcrumbList` |

The search action is only declared because `?q=` genuinely works; the FAQ markup is only declared
because the answers are visibly on the page. Markup that claims more than the document says is a
spam signal, not an optimisation.

## What makes a page answerable

A row is not a name and a link. It answers, in this order: what it is (one sentence with the licence,
the state and the date), the facts (licence and class, state, quality, verification date, domain, type),
what the catalogue says it does, **when to use it**, **when to think twice**, the planning areas it
serves, five related rows, and a citation line:

> Skills Directory, "gatling", verified 2026-12-10. `/repo/gatling/gatling/` — licence as reported by
> GitHub: Apache-2.0.

That is the shape an answer engine extracts: a claim, its scope, its date, its source, and a stable URL.
The "think twice" list is generated from the row's own data (licence class, maintenance state, quality
signal), not from adjectives — an archived copyleft repository says so.

## Machine-readable files

- **`llms.txt`** — what the site is and is not, the canonical origin, every pack and role as a link, the
  data endpoint, and the citation rule. Generated from the catalogue, so the counts cannot drift.
- **`llms-full.txt`** — every row, pack, role and area in plain text, with licence, state, quality,
  verification date and URL. About 150 KB: small enough to hand a model, complete enough to cite.
- **`/data/catalogue.json`** — the source the pages are generated from. Linked from the home page as
  `rel="alternate" type="application/json"`.
- **`feed.xml`** — 50 most recently verified rows as Atom, with per-entry `<updated>` dates.
- **`robots.txt`** — allows everything public, disallows `/search`, and names the AI agents it welcomes
  (`GPTBot`, `OAI-SearchBot`, `ClaudeBot`, `Claude-User`, `PerplexityBot`, `Google-Extended`,
  `Applebot-Extended`, `CCBot`, `Bingbot`) with the same rules. Allowing them is a decision, written
  down where an operator can change it: the catalogue is CC BY 4.0 and free to quote with attribution.

`sitemap.xml` and `feed.xml` need absolute URLs, so they are only written when `baseUrl` is set.
`llms.txt` works either way (root-relative links until then).

## Set the origin before you deploy

`site.config.json`:

```json
{
  "baseUrl": "https://your-domain.example"
}
```

With it empty, canonicals stay relative (valid, resolved against the page), `og:image` is omitted, and
no sitemap, feed or `Sitemap:` line is written — guessing a domain would put someone else's host in
your canonical tags. With it set, the build emits absolute canonicals, `og:url`, `og:image`,
`twitter:image`, `sitemap.xml`, `feed.xml`, `Sitemap:` in robots, absolute URLs in `security.txt`, and
`<meta name="site-origin">` for the installed app's share links.

```console
$ echo '{"baseUrl": "https://skills.example.com"}' > site.config.json
$ python3 tools/build_app.py && sh tools/vercel_build.sh
```

## Verify it, rather than trusting this page

```console
$ sh tools/vercel_build.sh
$ python3 -m http.server 8099 --directory app/www
$ curl -s localhost:8099/repo/gatling/gatling/ | grep -E "<title>|canonical|robots|ld\\+json" | head
$ curl -s localhost:8099/faq/ | grep -c "FAQPage"           # 1
$ curl -s localhost:8099/llms.txt | head -12
$ curl -s localhost:8099/llms-full.txt | grep -c "^## "     # every row plus packs, roles, areas
$ curl -s localhost:8099/robots.txt
$ curl -s localhost:8099/sitemap.xml | head -3              # only when baseUrl is set
```

Automated proof lives in `app/tests/test_prerender.py` (30 tests): titles and descriptions unique and
in range, one canonical per page, the robots policy per page class, `WebPage` naming the page and the
publisher, the FAQ's structured answers appearing in the visible text, `llms.txt` linking every pack
and role, the Atom feed well-formed and dated, a row page carrying guidance and at least four
neighbour links, and every internal link resolving to a file that exists.

After deploying:

1. **Search Console** → add the property, submit `/sitemap.xml`, *URL Inspection* on
   `/repo/gatling/gatling/` — the rendered HTML must show the same licence and date as the source.
2. **Rich Results Test** on a row (`SoftwareSourceCode`, `BreadcrumbList`) and on `/faq/`
   (`FAQPage`) — Google currently restricts FAQ rich results to authoritative sites, but the markup is
   valid and other engines and assistants still read it.
3. **Bing Webmaster Tools** → import from Search Console. Bing feeds several assistants' indexes.
4. **An answer engine** → ask it about a row, a licence class or "which repository for load testing",
   and check whether it cites a `/repo/…` URL with the verification date.
5. **A link preview** → paste a row URL into a chat app. It should show the repository and the
   licence, not "Skills Directory".

## What this deliberately does not do

- **No per-language URLs.** The interface translates on the client (English, French, Spanish), so one
  document serves all three; `hreflang` would be a lie.
- **No indexed search result pages.** `?q=…` is `Disallow`ed and not in the sitemap; the catalogue page
  is the one worth ranking.
- **No cloaking, keyword stuffing or invented ratings.** Crawlers get exactly what a reader gets,
  including the "think twice" caveats and the "nothing here was executed" line. There is no
  `AggregateRating`, no review count and no `HowTo` on pages that are not a procedure.
- **No third-party scripts.** Not even analytics: the CSP forbids them, and adding one would be a
  product decision, not an SEO tweak.

## What is left for the owner

The domain (`baseUrl`), Search Console and Bing verification, a submit of the sitemap, and — if you
want faster discovery than a crawl — an IndexNow key for Bing/Yandex. Each is a console step, not a
code change; `docs/PRODUCTION-READINESS.md` carries the ordered list.
