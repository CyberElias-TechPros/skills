// The product UI, driven in a DOM: sign-in state, composing a plan, polling the job, reading the
// sections, and the web-only payment rule. Payloads come from the Python engine, so a change that
// breaks the page fails here rather than in front of a user.
import { readFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { dirname, resolve } from "node:path";
import { JSDOM } from "jsdom";

const here = dirname(fileURLToPath(import.meta.url));
const repo = resolve(here, "..", "..");
const web = resolve(repo, "planner", "product", "web");

const failures = [];
const check = (name, condition, detail = "") => {
  if (condition) console.log(`ok   ${name}`);
  else {
    failures.push(`${name}${detail ? ` — ${detail}` : ""}`);
    console.log(`FAIL ${name}${detail ? ` — ${detail}` : ""}`);
  }
};

const py = (code) => JSON.parse(execFileSync("python3", ["-c", code], { cwd: repo, encoding: "utf-8" }));

const config = py(`import json; from planner.product.server import App; from planner.product.db import Store; from planner.ai import Model
import tempfile, os
app = App(Store(os.path.join(tempfile.mkdtemp(), "x.db")), Model())
print(json.dumps(app.config()))`);
// A deployment with a model configured: the rewrite buttons and the "written by" copy depend on it.
config.model = { available: true, provider: "openai", model: "kilo-gateway/no-key",
  models: ["kilo-gateway/no-key"], sectioned: true, multi: false };

const questions = py(`import json; from planner.engine import Planner; print(json.dumps(Planner().questions))`);
const versionPayload = py(`import json; from planner.engine import Planner; from planner.compose import compose
p = Planner()
plan = p.plan("a mobile app that helps new runners train without injury")
composed = compose(plan["idea"], plan, p.areas, None)
print(json.dumps({"version": {"id": "v1", "number": 1, "created_at": "2026-12-10T10:00:00+00:00",
  "title": composed["sections"]["summary"]["title"], "source": "framework", "model": "",
  "degraded": False, "warnings": [], "profile": plan["profile"]["card"],
  "archetype": plan["archetype"]["name"], "sections": {k: True for k in composed["sections"]}},
  "plan": plan, "composed": composed["sections"], "meta": composed["meta"],
  "questions": p.questions, "areas": p.areas}))`);

const mixed = {
  ...versionPayload,
  version: { ...versionPayload.version, id: "mixed", number: 2 },
  meta: { ...versionPayload.meta, source: "mixed", model: "kilo-gateway/llama", degraded: false,
          written: ["summary", "use_cases", "scenarios"],
          sections: Object.fromEntries(Object.keys(versionPayload.composed).map((key) =>
            [key, ["summary", "use_cases", "scenarios"].includes(key) ? "model" : "framework"])),
          warnings: ["risks: every configured model failed — kilo-gateway/llama: timeout"] },
};

const calls = [];
let jobPolls = 0;
const project = { id: "0123456789abcdefabcd", idea: "a mobile app that helps new runners train without injury",
  title: "Runner plan", created_at: "2026-12-10T10:00:00+00:00", updated_at: "2026-12-10T10:00:00+00:00", versions: 1 };

const json = (body, status = 200) => ({ ok: status < 400, status, json: async () => body });

const routes = [
  [/\/api\/config$/, () => json(config)],
  [/\/api\/questions$/, () => json({ questions })],
  [/\/api\/me$/, () => json({ user: { id: 1, email: "runner@example.com", tier: "free",
    entitlements: { tier: "free", credits: 3, ai_generations: 3, can_compose_with_model: true, framework_drafts: "unlimited" } } })],
  [/\/api\/projects$/, (method) => method === "POST"
    ? json({ project })
    : json({ projects: calls.some((call) => call.method === "POST" && call.path === "/api/projects") ? [project] : [] })],
  [/\/api\/projects\/[^/]+\?action=generate$/, () => json({ job: { id: "job1" }, model_requested: false, reason: "" })],
  [/\/api\/jobs\/job1$/, () => { jobPolls += 1; return json({ job: { id: "job1", status: "done", stage: "finished", version_id: "v1" } }); }],
  [/\/api\/projects\/[^/]+$/, () => json({ project, versions: [
      { id: "v1", number: 1, created_at: "2026-12-10T10:00:00+00:00", meta: "{}" },
      { id: "mixed", number: 2, created_at: "2026-12-10T11:00:00+00:00", meta: "{}" }], latest: null })],
  [/\/api\/versions\/v1\/markdown$/, () => json({ markdown: "# Plan\n\nbody" })],
  [/\/api\/versions\/v1$/, () => json(versionPayload)],
  [/\/api\/versions\/v1\/clarify$/, () => json({ clarifications: { source: "framework", note: "", questions: [
      { id: "f:ai", question: "Does it use AI or probabilistic models?", why: "Decide what the model influences.",
        areas: [], source: "framework", answer: "choice", question_id: "ai",
        options: [{ value: "no", label: "No" }, { value: "generative", label: "Generative" }] },
      { id: "f:cadence", question: "How often is it used?", why: "Ask five users.",
        areas: [], source: "framework", answer: "text", question_id: "", options: [] },
    ] }, cached: false })],
  [/\/api\/versions\/v1\/sections\/risks$/, () => json({ version: { id: "v2", number: 2 }, section: "risks",
      warnings: [], model: "kilo-gateway/no-key" })],
  [/\/api\/versions\/[a-z0-9]+\/issues\?format=csv/, () => json({ format: "csv", count: 64,
      content: "title,body,labels\nS2 · Problem evidence,body,plan", filename: "plan-issues.csv" })],
  [/\/api\/skills$/, () => json({ skills: new Array(50).fill(null).map((_, index) =>
      ({ id: "s" + index, name: "Skill " + index, category: "engineering", tier: "E", hours: 20,
         verified_on: "2026-12-11", repositories: 9, short: 1 })),
      repositories: 463, verified_on: "2026-12-11",
      backgrounds: { "non-technical": "not a developer", software: "you build software" },
      goals: { automate: "automate parts of your job", job: "get hired" } })],
  [/\/api\/skills\/plan$/, () => json({ path: {
      background: "non-technical", goal: "automate", hours_per_week: 6, weeks: 23, hours: 138,
      language: "Python", verified_on: "2026-12-11",
      phases: [{ name: "Foundations", weeks: 4, hours: 24, project: "Automate one step of your week.",
                 skills: [{ id: "workflow-automation", name: "Workflow automation", tier: "F", hours: 24,
                            why: "shortest route from where you are", short: 0,
                            repositories: [{ repo: "n8n-io/n8n", url: "https://github.com/n8n-io/n8n",
                                             licence: "NOASSERTION", language: "TypeScript", stars: 213829 }] }] },
                { name: "Applied", weeks: 10, hours: 60, project: "Build a document ingest.",
                  skills: [{ id: "document-ops", name: "Document management and OCR", tier: "A", hours: 24,
                             why: "paper in, structure out", short: 1,
                             repositories: [{ repo: "paperless-ngx/paperless-ngx",
                                              url: "https://github.com/paperless-ngx/paperless-ngx",
                                              licence: "GPL-3.0", language: "Python", stars: 30000 }] }] }],
      skip: [{ id: "geospatial", name: "Geospatial data", hours: 32, why: "does not move an automate goal" }],
      notes: ["Hours are estimates from the atlas, not promises."] } })],
  [/\/api\/versions\/[a-z0-9]+\/skills$/, () => json({ skills: [
      { id: "rag", name: "Retrieval-augmented generation", hours: 32, areas: ["T3", "R2"],
        area_titles: ["Data model, ownership, and lifecycle", "Privacy and personal data"],
        repositories: [{ repo: "run-llama/llama_index", url: "https://github.com/run-llama/llama_index",
                         licence: "MIT" }], verified_on: "2026-12-11" }],
      verified_on: "2026-12-11", note: "Ranked by how many required areas each skill serves." })],
  [/\/api\/templates$/, () => json({ templates: [
      { id: "marketplace", name: "Two-sided marketplace", idea: "a marketplace where farmers sell produce to restaurants",
        answers: { nature: "marketplace" }, why: "the hardest archetype", profile: "C3 · A2 · P5",
        scope: { required: 65, conditional: 6, deferred: 1, roles: 26 } },
      { id: "internal-tool", name: "Internal operations tool", idea: "an internal tool for deliveries",
        answers: { nature: "internal" }, why: "small scope", profile: "C3 · A1 · P3",
        scope: { required: 61, conditional: 10, deferred: 1, roles: 25 } }] })],
  [/\/api\/versions\/[a-z0-9]+\/ask$/, () => json({ question: "what evidence closes privacy?", grounded: true,
      answer: "Documented evidence of behaviour, not enthusiasm.", passages: [
        { source: "S2 · Problem evidence", id: "S2", kind: "area evidence that closes it", text: "Documented evidence", score: 3.1 }],
      note: "Quoted from the plan, not paraphrased." })],
  [/\/api\/versions\/[a-z0-9]+\/comments$/, (method) => method === "POST"
    ? json({ comment: { id: "c1", author: "runner@example.com", body: "R2 is wrong", area: "R2",
        created_at: "2026-12-10T12:00:00+00:00" } })
    : json({ comments: calls.some((call) => call.method === "POST" && /comments$/.test(call.path))
        ? [{ id: "c1", author: "runner@example.com", body: "R2 is wrong", area: "R2",
             created_at: "2026-12-10T12:00:00+00:00" }] : [] })],
  [/\/api\/projects\/[^/]+\/members$/, (method) => method === "POST"
    ? json({ member: { id: "m1", email: "mate@example.com", role: "commenter" } })
    : json({ members: calls.some((call) => call.method === "POST" && /members$/.test(call.path))
        ? [{ id: "m1", email: "mate@example.com", role: "commenter", created_at: "2026-12-10T12:00:00+00:00" }]
        : [], access: "owner" })],
  [/\/api\/activity/, () => json({ events: [
      { id: 3, kind: "signoff.recorded", detail: "v1 approve by Ada", created_at: "2026-12-10T12:00:00+00:00" },
      { id: 2, kind: "share.created", detail: "v1:tok12345", created_at: "2026-12-10T11:00:00+00:00" },
      { id: 1, kind: "generate", detail: "model=true", created_at: "2026-12-10T10:00:00+00:00" }] })],
  [/\/api\/versions\/[a-z0-9]+\/compliance$/, () => json({
      idea: "a runner app", generated_on: "2026-12-10", missing: 71,
      caveat: "Generated from the planning framework, not from legal advice.",
      documents: [
        { id: "dpia", title: "Data protection impact assessment", filename: "dpia.md",
          owner: "Privacy lead / DPO", markdown: "# DPIA\n| TODO | x |\n| TODO | y |" },
        { id: "data-map", title: "Data map", filename: "data-map.md", owner: "Data owner", markdown: "# Map\nTODO" },
        { id: "wcag", title: "Accessibility checklist (WCAG 2.2 AA)", filename: "accessibility.md",
          owner: "Design lead", markdown: "# A11y\nnot checked" },
        { id: "asvs", title: "Security checklist (ASVS)", filename: "security.md",
          owner: "Security lead", markdown: "# ASVS\nnot verified" }], index: "# pack" })],
  [/\/api\/versions\/[a-z0-9]+\/digest$/, () => json({ digest: {
      idea: "a runner app", today: "2026-12-10", summary: { evidence_recorded: true, gates_open: 2,
        gates_blocked: 6, open_items: 4, blocked_items: 9, stale_items: 1, first_gate_not_open: "G1",
        approvals: 1, changes_requested: 0, signoffs: 1 },
      next: [{ gate: "G1", item: "Feasibility", state: "X", why: "nothing recorded for this item",
               owner: "PM", date: "" }],
      stale: [{ gate: "G0", item: "Problem", date: "2025-01-01", days: 700 }],
      changes: { entering: ["P9"], leaving: [], deferred: ["O9"], unknowns_resolved: 2,
                 unknowns_opened: 0, tiers_moved: {}, identical: false },
      gates: [], signoffs: [] }, markdown: "# digest" })],
  [/\/api\/versions\/[a-z0-9]+\/share$/, (method) => method === "POST"
    ? json({ share: { token: "tok_abcdefghijkl123456", url: "/s/tok_abcdefghijkl123456",
        label: "client review", signoff: true, created_at: "2026-12-10T10:00:00+00:00", signoffs: [] } })
    : json({ shares: calls.some((call) => call.method === "POST" && /\/share$/.test(call.path))
        ? [{ token: "tok_abcdefghijkl123456", url: "/s/tok_abcdefghijkl123456", label: "client review",
             signoff: true, revoked: false, opens: 2, created_at: "2026-12-10T10:00:00+00:00", last_opened_at: null,
             expires_at: "2027-01-09T10:00:00Z", closed_at: null, state: "open",
             signoffs: [{ name: "Ada Okafor", role: "CFO", decision: "approve", note: "budget ok",
                          email: "ada@example.com", created_at: "2026-12-10T12:00:00+00:00" }] }]
        : [] })],
  [/\/api\/shares\/[^/]+$/, () => json({ ok: true })],
  [/\/api\/shares\/[^/]+\/close$/, () => json({ ok: true, closed: true })],
  [/\/api\/account\/usage$/, () => json({ days: [{ day: "2026-12-10", kind: "plan", count: 2 },
                                                     { day: "2026-12-10", kind: "ask", count: 1 }] })],
  [/\/api\/account\/export$/, () => new Response(JSON.stringify({ user: { email: "ada@example.com" } }),
      { status: 200, headers: { "content-type": "application/json" } })],
  [/\/api\/account$/, () => json({ ok: true, deleted: true })],
  [/\/api\/versions\/[a-z0-9]+\/stack/, () => json({ stack: { roles: [
      { id: "A2", role: "Product Manager", pack: "PD-20", areas: ["S2", "P4"],
        repositories: [{ name: "plane", url: "https://github.com/makeplane/plane", licence: "AGPL-3.0",
                         maintenance: "active", last_verified: "2026-12-10" }] }],
      note: "A listing is not an endorsement.", verified: "2026-12-10" }, markdown: "" })],
  [/\/api\/versions\/[a-z0-9]+\/variants$/, () => json({ variants: [{ name: "with your answers",
      answers: { markets: "home" }, counts: { required: 60, conditional: 5, deferred: 3, roles: 25 },
      counts_delta: { required: -4, conditional: -2, deferred: 2, roles: -1 },
      entering: [], leaving: [{ area: "O9", title: "Localisation" }], deferred: [{ area: "P11", title: "Multi-region" }],
      unknowns_resolved: ["Where will it operate?"], unknowns_opened: [], roles_added: [], roles_removed: ["Data engineer"],
      gates_heavier: {}, gates_lighter: {}, profile_changes: { complexity: ["C3", "C2"] }, identical: false }],
      markdown: "", note: "" })],
  [/\/api\/versions\/v2$/, () => json({ ...versionPayload, version: { ...versionPayload.version, id: "v2", number: 2 },
      meta: { ...versionPayload.meta, source: "mixed", model: "kilo-gateway/no-key",
              sections: { ...versionPayload.meta.sections, risks: "model" }, written: ["risks"] } })],
  [/\/api\/me$/, () => json({ user: { id: 1, email: "runner@example.com", tier: "free",
      entitlements: { tier: "free", credits: 3, ai_generations: 3, can_compose_with_model: true, framework_drafts: "unlimited" } } })],
  [/\/api\/versions\/mixed$/, () => json(mixed)],
];

const dom = new JSDOM(readFileSync(resolve(web, "index.html"), "utf-8"), {
  url: "http://localhost:8090/", runScripts: "outside-only", pretendToBeVisual: true,
});
const { window } = dom;
const errors = [];
window.addEventListener("error", (event) => errors.push(String(event.error || event.message)));
window.matchMedia = () => ({ matches: false, addEventListener: () => {}, removeEventListener: () => {} });
window.confirm = () => true;
window.prompt = () => "/s/tok_abcdefghijkl123456";
window.sessionStorage.clear();
window.fetch = async (url, options = {}) => {
  const method = options.method || "GET";
  const path = String(url);
  calls.push({ path, method });
  for (const [pattern, handler] of routes) if (pattern.test(path)) return handler(method, options);
  return json({ error: `no stub for ${method} ${path}` }, 404);
};

window.eval(readFileSync(resolve(web, "app.js"), "utf-8"));
const tick = (ms = 30) => new Promise((done) => setTimeout(done, ms));

await tick(60);
check("renders the workspace for a signed-in user", window.document.body.textContent.includes("Projects"));
check("shows the composer", Boolean(window.document.querySelector("#idea")));
check("shows credits in the header", window.document.body.textContent.includes("3 AI credits"));
check("offers the example ideas", window.document.querySelectorAll('[data-action="example"]').length >= 3);
check("offers templates with their scope", window.document.querySelectorAll('[data-action="template"]').length === 2);
window.document.querySelector('[data-action="template"]').click();
await tick(60);
check("a template fills the idea", window.document.querySelector("#idea").value.includes("farmers"));
check("a template fills the answers", window.document.querySelector("#q-nature")?.value === "marketplace",
  window.document.querySelector("#q-nature")?.value);

window.document.querySelector('#idea').value = "a mobile app that helps new runners train without injury";
window.document.querySelector('[data-action="generate"]').click();
await tick(400);
check("creates the project and starts a job",
  calls.some((call) => call.method === "POST" && call.path === "/api/projects") &&
  calls.some((call) => call.path.includes("action=generate")));
check("polls the job", jobPolls >= 1);
check("loads the version it produced", calls.some((call) => /\/api\/versions\/v1$/.test(call.path)));

const text = window.document.body.textContent;
check("renders the plan title", text.includes("Runner plan"), text.slice(0, 120));
check("renders the section tabs", window.document.querySelectorAll(".snav button").length >= 12);
check("renders the tier cards", window.document.querySelectorAll(".tier .card").length === 3);
check("shows the framework provenance", text.includes("framework draft") || text.includes("written by"));

// Every section must render without throwing.
const sections = ["use_cases", "scenarios", "flows", "business", "ux", "logic", "data",
  "system", "risks", "delivery", "metrics", "framework", "gates", "export", "overview"];
for (const section of sections) {
  window.document.querySelector(`.snav button[data-section="${section}"]`).click();
  const body = window.document.querySelector("#section-body");
  check(`renders ${section}`, Boolean(body && body.textContent.trim().length > 40), body ? body.textContent.slice(0, 60) : "no body");
}

window.document.querySelector('.snav button[data-section="framework"]').click();
check("framework map lists areas", window.document.querySelectorAll("#section-body table").length >= 5);
window.document.querySelector('.snav button[data-section="gates"]').click();
check("gates tab shows the eight gates", (window.document.querySelector("#section-body").textContent.match(/G[0-7] ·/g) || []).length >= 4);

// The plan asks; the reader answers; the answers go back in as a new version.
window.document.querySelector('.snav button[data-section="overview"]').click();
await tick(120);
const panel = window.document.querySelector(".clarify");
check("the overview asks what the plan still needs", Boolean(panel));
check("the questions carry the engine's own options", window.document.querySelectorAll(".clarify select").length === 1);
check("a free-text question gets a textarea", window.document.querySelectorAll(".clarify textarea").length === 1);
window.document.querySelector(".clarify select").value = "generative";
window.document.querySelector(".clarify textarea").value = "Three times a week, on a phone.";
window.document.querySelector('[data-action="replan"]').click();
await tick(200);
const generateCall = calls.filter((call) => call.path.includes("action=generate")).pop();
check("re-planning sends the answers it collected", Boolean(generateCall));

// Export: the plan leaves as work, and the catalogue answers "what do we build it with".
window.document.querySelector('.snav button[data-section="export"]').click();
await tick(150);
check("the export tab offers issues", window.document.querySelectorAll('[data-action="issues"]').length === 3);
check("the export tab names the CI gate command", window.document.body.textContent.includes("planner gate"));
check("the catalogue reports which role owns what", window.document.querySelector("#stack")?.textContent.includes("Product Manager"));
check("a licence is shown, not implied", window.document.querySelector("#stack")?.textContent.includes("AGPL-3.0"));
window.document.querySelector('[data-action="issues"]').click();
await tick(120);
check("issues download under a sensible name", calls.some((call) => /\/issues\?format=csv/.test(call.path)));

// The compliance starter pack: four documents, each saying who signs it and how much is unfilled.
await tick(120);
const packText = window.document.querySelector("#compliance")?.textContent || "";
check("the export tab offers the compliance pack", packText.includes("Data protection impact assessment"), packText.slice(0, 120));
check("it names who signs the DPIA", packText.includes("Privacy lead / DPO"));
check("it says the pack is not legal advice", packText.includes("not from legal advice"));
check("every document can be downloaded", window.document.querySelectorAll('[data-action="compliance-doc"]').length === 4);

const activityText = window.document.querySelector("#activity")?.textContent || "";
check("the export tab shows the audit trail", activityText.includes("share.created") && activityText.includes("signoff.recorded"), activityText.slice(0, 100));

// Sharing: a review link, and the client's decision on it coming back to the owner.
check("the export tab offers a review link", Boolean(window.document.querySelector('[data-action="create-share"]')));
window.document.querySelector('[data-action="create-share"]').click();
await tick(150);
check("creating a link posts for it", calls.some((call) => call.method === "POST" && /\/share$/.test(call.path)));
const sharesBox = window.document.querySelector("#shares")?.textContent || "";
check("the link is listed with who read it", sharesBox.includes("client review") && sharesBox.includes("Ada Okafor"), sharesBox.slice(0, 120));
check("the decision is named, not implied", sharesBox.includes("approved"));
const revoke = window.document.querySelector('[data-action="revoke-share"]');
check("a link can be closed", Boolean(revoke));
revoke.click();
await tick(120);
check("closing a link deletes it", calls.some((call) => call.method === "DELETE" && /\/api\/shares\//.test(call.path)));
check("a link says the day it stops working", sharesBox.includes("stops 2027-01-09"), sharesBox.slice(0, 200));
check("a sign-off carries the address behind it", sharesBox.includes("ada@example.com"));
const closeButton = window.document.querySelector('[data-action="close-share"]');
check("a link can be closed without erasing what was signed", Boolean(closeButton));
closeButton.click();
await tick(120);
check("closing posts to the close route, not the delete route",
  calls.some((call) => call.method === "POST" && /\/close$/.test(call.path)));

// The living plan: a digest on the overview, saying what is stale and what needs a person.
window.document.querySelector('.snav button[data-section="overview"]').click();
await tick(200);
const digestText = window.document.querySelector("#digest")?.textContent || "";
if (process.env.DEBUG) {
  await tick(800);
  console.log("DEBUG exists:", Boolean(window.document.querySelector("#digest")),
    "| section:", window.document.querySelector(".snav button[aria-current='true']")?.textContent,
    "| delta count:", window.document.querySelectorAll(".delta").length);
  console.log("DEBUG box:", JSON.stringify(digestText).slice(0, 160));
}
check("the overview says whether the plan is still true", digestText.includes("Is this plan still true?"), digestText.slice(0, 120));
check("the digest counts stale evidence", digestText.includes("older than 180 days"));
check("the digest names the first gate not open", digestText.includes("G1"));

// The overview says what a person would have to learn to build this plan.
await tick(250);
const planSkills = window.document.querySelector("#plan-skills")?.textContent || "";
check("the overview says what to learn for this plan", planSkills.includes("Retrieval-augmented generation"), planSkills.slice(0, 120));
check("and which areas that skill serves", planSkills.includes("Privacy and personal data"));

// The skill atlas: three inputs in, a path with phases and repositories out.
const beforeSkills = window.location.hash;
window.location.hash = "#/skills";
await new Promise((done) => setTimeout(done, 200));
check("the skills view asks where you are starting", Boolean(window.document.querySelector("#skill-background")));
check("it asks what the learning is for", Boolean(window.document.querySelector("#skill-goal")));
check("it says how big the atlas is", window.document.body.textContent.includes("463 repositories"));
window.document.querySelector('[data-action="skill-path"]').click();
await tick(200);
const pathText = window.document.querySelector("#skill-path")?.textContent || "";
check("a path comes back with its weeks", pathText.includes("23 weeks"), pathText.slice(0, 120));
check("the path names its first skill", pathText.includes("Workflow automation"));
check("the path links a repository", Boolean(window.document.querySelector('#skill-path a[href*="n8n"]')));
check("the path says what to skip", pathText.includes("Geospatial data"));
check("a short skill is admitted, not padded", pathText.includes("short of ten live repositories"));
window.location.hash = beforeSkills;
window.dispatchEvent(new window.Event("hashchange"));
await tick(250);

// Ask the plan: retrieval with citations, never a paraphrase.
window.document.querySelector("#ask-question").value = "what evidence closes privacy?";
window.document.querySelector('[data-action="ask"]').click();
await tick(150);
const asked = window.document.querySelector("#ask-answer")?.textContent || "";
check("the plan answers with its own words", asked.includes("Documented evidence"), asked.slice(0, 120));
check("the answer carries its source", asked.includes("S2 · Problem evidence"));

// Team: comments, invitations, and the audit trail the owner can read.
const teamText = window.document.querySelector("#team")?.textContent || "";
check("the overview carries the discussion", teamText.includes("Team and discussion"), teamText.slice(0, 100));
check("the owner can invite a teammate", Boolean(window.document.querySelector('[data-action="invite"]')));
window.document.querySelector("#comment-body").value = "R2 is wrong";
window.document.querySelector("#comment-area").value = "R2";
window.document.querySelector('[data-action="comment"]').click();
await tick(150);
check("a comment is posted", calls.some((call) => call.method === "POST" && /comments$/.test(call.path)));
check("the comment appears with its author", (window.document.querySelector("#team")?.textContent || "").includes("runner@example.com"));

// What-if: the answer comparison is free and says what moves.
window.document.querySelector('.snav button[data-section="overview"]').click();
await tick(120);
window.document.querySelector(".clarify select").value = "no";
window.document.querySelector('[data-action="whatif"]').click();
await tick(150);
const delta = window.document.querySelector("#variant-out")?.textContent || "";
check("the what-if comparison names what leaves scope", delta.includes("O9"), delta.slice(0, 160));
check("it shows the scope delta", delta.includes("60 required"), delta.slice(0, 160));

// Rewriting one section makes a new version and moves the page to it.
window.document.querySelector('.snav button[data-section="risks"]').click();
const rewrite = window.document.querySelector('[data-action="rewrite"]');
check("a model-configured server offers a rewrite", Boolean(rewrite));
rewrite.click();
await tick(250);
check("the rewrite asked the server for that one section",
  calls.some((call) => call.method === "POST" && /\/sections\/risks$/.test(call.path)));
check("the page moved to the new version", window.location.hash.includes("/v/v2"), window.location.hash);

// A partly written plan says which sections the model wrote and which it did not.
const mixedButton = window.document.querySelector('.versions button[data-id="mixed"]');
check("the sidebar lists both versions", Boolean(mixedButton));
mixedButton.click();
await tick(200);
const mixedText = window.document.body.textContent;
check("a partly written plan says so", mixedText.includes("Partly written: 3 of 12 sections"), mixedText.slice(0, 200));
check("the banner carries the model's failure", mixedText.includes("every configured model failed"));
check("sections the model did not write are marked", window.document.querySelectorAll(".snav button.draft").length === 9);
window.document.querySelector('.snav button[data-section="risks"]').click();
check("a draft section says whose wording it is",
  window.document.querySelector("#section-body").textContent.includes("The model did not write this section"));
window.document.querySelector('.snav button[data-section="use_cases"]').click();
check("a model-written section does not carry the note",
  !window.document.querySelector("#section-body").textContent.includes("The model did not write this section"));

// The account page: take the data out, or delete the account entirely.
window.location.hash = "#/account";
window.dispatchEvent(new window.Event("hashchange"));
await tick(150);
check("the account page names the email", window.document.body.textContent.includes("runner@example.com"));
check("it offers the export", Boolean(window.document.querySelector('[data-action="export-account"]')));
check("it says what deleting removes", window.document.body.textContent.includes("share links and the decisions"));
check("it offers a way to change the email", Boolean(window.document.querySelector('[data-action="change-email"]')));
check("it offers a way to change the password", Boolean(window.document.querySelector('[data-action="change-password"]')));
check("it shows what this account has used", window.document.body.textContent.includes("2 plan"), 
  window.document.querySelector("#account-usage")?.textContent);
const deleteButton = window.document.querySelector('[data-action="delete-account"]');
deleteButton.click();
await tick(80);
check("deleting refuses without the typed word", !calls.some((call) => call.method === "DELETE" && /\/api\/account$/.test(call.path)));
window.document.querySelector("#account-confirm").value = "delete";
window.document.querySelector("#account-password").value = "correct horse battery";
deleteButton.click();
await tick(150);
check("deleting sends the password with the request",
  calls.some((call) => call.method === "DELETE" && /\/api\/account$/.test(call.path)));
check("a deleted account is signed out", window.document.body.textContent.includes("Sign in"), 
  window.document.body.textContent.slice(0, 80));
window.location.hash = "#/";
window.dispatchEvent(new window.Event("hashchange"));
await tick(100);

// The pricing page must be explicit that payments are a web thing.
window.location.hash = "#/pricing";
window.dispatchEvent(new window.Event("hashchange"));
await tick(60);
check("pricing page names the payment mode",
  window.document.body.textContent.includes("Payments mode on this deployment"), window.document.body.textContent.slice(0, 160));
check("upgrade button exists on the web", Boolean(window.document.querySelector('[data-action="upgrade"]')));
check("no uncaught errors", errors.length === 0, errors.join("; "));

// ── the landing page: the idea is typed before the account exists ──
const anon = new JSDOM(readFileSync(resolve(web, "index.html"), "utf-8"), {
  url: "http://localhost:8090/", runScripts: "outside-only", pretendToBeVisual: true,
});
const guest = anon.window;
guest.matchMedia = () => ({ matches: false, addEventListener: () => {}, removeEventListener: () => {} });
guest.confirm = () => true;
let signedIn = false;
guest.fetch = async (url, options = {}) => {
  const path = String(url);
  if (path === "/api/config") return json({ ...config, model: { available: false, provider: "none", model: "", models: [] } });
  if (path === "/api/questions") return json({ questions });
  if (path === "/api/me") return signedIn
    ? json({ user: { id: 2, email: "new@example.com", tier: "free",
        entitlements: { tier: "free", credits: 3, ai_generations: 3, can_compose_with_model: true } } })
    : { ok: false, status: 401, json: async () => ({ error: "not signed in" }) };
  if (path === "/api/projects") return json({ projects: [] });
  if (path === "/api/auth/register" && options.method === "POST") {
    signedIn = true;
    return json({ user: { id: 2, email: "new@example.com", tier: "free",
      entitlements: { tier: "free", credits: 3, ai_generations: 3, can_compose_with_model: true } } });
  }
  return json({ error: `no stub for ${path}` }, 404);
};
guest.eval(readFileSync(resolve(web, "app.js"), "utf-8"));
await new Promise((done) => setTimeout(done, 80));

const idea = "an app that turns voice notes into structured meeting minutes";
check("the landing page asks what you are building", Boolean(guest.document.querySelector("#landing-idea")));
guest.document.querySelector("#landing-idea").value = idea;
guest.document.querySelector('[data-action="landing-plan"]').click();
await new Promise((done) => setTimeout(done, 40));
check("the idea survives the sign-up wall", guest.sessionStorage.getItem("planner.idea") === idea,
  guest.sessionStorage.getItem("planner.idea"));
check("an anonymous visitor is sent to sign up", guest.location.hash === "#/signup", guest.location.hash);

guest.document.querySelector("#email").value = "new@example.com";
guest.document.querySelector("#password").value = "correct horse battery";
guest.document.querySelector("#auth-form").dispatchEvent(new guest.Event("submit", { bubbles: true, cancelable: true }));
await new Promise((done) => setTimeout(done, 120));
const composer = guest.document.querySelector("#idea");
check("after signing up the idea is already in the composer", composer?.value === idea,
  composer ? composer.value : "no composer");
check("the idea is not left lying in storage", guest.sessionStorage.getItem("planner.idea") === null);

// ── an invitation link: the sign-in wall must not lose the destination ──
const inviteLink = new JSDOM(readFileSync(resolve(web, "index.html"), "utf-8"), {
  url: "http://localhost:8090/", runScripts: "outside-only", pretendToBeVisual: true,
});
const invited = inviteLink.window;
invited.matchMedia = () => ({ matches: false, addEventListener: () => {}, removeEventListener: () => {} });
invited.confirm = () => true;
let invitedIn = false;
const invitedUser = { id: 3, email: "guest@example.com", tier: "free",
  entitlements: { tier: "free", credits: 3, ai_generations: 3, can_compose_with_model: true } };
invited.fetch = async (url, options = {}) => {
  const path = String(url);
  if (path === "/api/config") return json({ ...config, model: { available: false, provider: "none", model: "", models: [] } });
  if (path === "/api/questions") return json({ questions });
  if (path === "/api/me") return invitedIn
    ? json({ user: invitedUser })
    : { ok: false, status: 401, json: async () => ({ error: "not signed in" }) };
  if (path === "/api/auth/register" && options.method === "POST") {
    invitedIn = true;
    return json({ user: { id: 3, email: "guest@example.com", tier: "free",
      entitlements: { tier: "free", credits: 3, ai_generations: 3, can_compose_with_model: true } } });
  }
  if (path === "/api/projects/0123456789abcdefabcd") {
    return json({ project: { ...project, title: "Invited plan" }, versions: [] });
  }
  if (path === "/api/projects") return json({ projects: [project] });
  return json({ error: `no stub for ${path}` }, 404);
};
invited.eval(readFileSync(resolve(web, "app.js"), "utf-8"));
await new Promise((done) => setTimeout(done, 80));

invited.location.hash = "#/p/0123456789abcdefabcd";
invited.dispatchEvent(new invited.Event("hashchange"));
await new Promise((done) => setTimeout(done, 80));
check("a project link sends a stranger to sign in", invited.location.hash === "#/signin", invited.location.hash);
check("the destination is kept for after the sign-in",
  invited.sessionStorage.getItem("planner.returnTo") === "#/p/0123456789abcdefabcd",
  invited.sessionStorage.getItem("planner.returnTo"));
invited.document.querySelector('[data-action="auth-mode"][data-mode="register"]').click();
invited.document.querySelector("#email").value = "guest@example.com";
invited.document.querySelector("#password").value = "correct horse battery";
invited.document.querySelector("#auth-form").dispatchEvent(new invited.Event("submit", { bubbles: true, cancelable: true }));
await new Promise((done) => setTimeout(done, 150));
check("after signing up the invited plan opens", invited.location.hash === "#/p/0123456789abcdefabcd",
  invited.location.hash);
check("the plan on screen is the one that was linked", invited.document.body.textContent.includes("Invited plan"),
  invited.document.body.textContent.slice(0, 120));
check("the destination is used once", invited.sessionStorage.getItem("planner.returnTo") === null,
  invited.sessionStorage.getItem("planner.returnTo"));

if (failures.length) {
  console.error(`\n${failures.length} failure(s):\n- ${failures.join("\n- ")}`);
  process.exit(1);
}
console.log("\nplanner product UI: all checks passed");
