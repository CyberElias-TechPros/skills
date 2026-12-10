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
  [/\/api\/versions\/mixed$/, () => json(mixed)],
];

const dom = new JSDOM(readFileSync(resolve(web, "index.html"), "utf-8"), {
  url: "http://localhost:8090/", runScripts: "outside-only", pretendToBeVisual: true,
});
const { window } = dom;
const errors = [];
window.addEventListener("error", (event) => errors.push(String(event.error || event.message)));
window.matchMedia = () => ({ matches: false, addEventListener: () => {}, removeEventListener: () => {} });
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

// The pricing page must be explicit that payments are a web thing.
window.location.hash = "#/pricing";
window.dispatchEvent(new window.Event("hashchange"));
await tick(60);
check("pricing page names the payment mode",
  window.document.body.textContent.includes("Payments mode on this deployment"), window.document.body.textContent.slice(0, 160));
check("upgrade button exists on the web", Boolean(window.document.querySelector('[data-action="upgrade"]')));
check("no uncaught errors", errors.length === 0, errors.join("; "));

if (failures.length) {
  console.error(`\n${failures.length} failure(s):\n- ${failures.join("\n- ")}`);
  process.exit(1);
}
console.log("\nplanner product UI: all checks passed");
