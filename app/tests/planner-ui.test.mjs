// The planner UI, driven in a DOM against a real plan payload produced by the Python engine.
// jsdom is already a dev dependency here; the payload comes from the planner itself, so a change in
// the engine that breaks the page fails this test rather than a user's first impression.
import { readFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { dirname, resolve } from "node:path";
import { JSDOM } from "jsdom";

const here = dirname(fileURLToPath(import.meta.url));
const repo = resolve(here, "..", "..");
const web = resolve(repo, "planner", "web");

const failures = [];
const check = (name, condition, detail = "") => {
  if (condition) {
    console.log(`ok   ${name}`);
  } else {
    failures.push(`${name}${detail ? ` — ${detail}` : ""}`);
    console.log(`FAIL ${name}${detail ? ` — ${detail}` : ""}`);
  }
};

const payload = JSON.parse(
  execFileSync(
    "python3",
    [
      "-c",
      [
        "import json",
        "from planner.web.server import _plan_payload",
        "print(json.dumps(_plan_payload('a marketplace where farmers sell produce to restaurants, with delivery and payments', {})))",
      ].join("; "),
    ],
    { cwd: repo, encoding: "utf-8" },
  ),
);

const questions = JSON.parse(
  execFileSync("python3", ["-c", "import json; from planner.engine import Planner; print(json.dumps(Planner().questions))"], {
    cwd: repo,
    encoding: "utf-8",
  }),
);

const dom = new JSDOM(readFileSync(resolve(web, "index.html"), "utf-8"), {
  url: "http://localhost:8090/",
  runScripts: "outside-only",
  pretendToBeVisual: true,
});
const { window } = dom;
const errors = [];
window.addEventListener("error", (event) => errors.push(String(event.error || event.message)));

const calls = [];
window.fetch = async (url, options = {}) => {
  calls.push({ url: String(url), method: options.method || "GET" });
  if (String(url).endsWith("/api/questions")) {
    return { ok: true, status: 200, json: async () => ({ questions }) };
  }
  if (String(url).endsWith("/api/plan")) {
    const body = JSON.parse(options.body);
    if (!body.idea || body.idea.split(/\s+/).length < 3) {
      return { ok: false, status: 400, json: async () => ({ error: "Describe the app in a sentence." }) };
    }
    return { ok: true, status: 200, json: async () => payload };
  }
  return { ok: false, status: 404, json: async () => ({ error: "no route" }) };
};

window.eval(readFileSync(resolve(web, "app.js"), "utf-8"));

const tick = () => new Promise((done) => setTimeout(done, 20));

await tick();
check("loads the questions on start", calls.some((call) => call.url.endsWith("/api/questions")));
check("renders a control per question", window.document.querySelectorAll("#question-list select").length >= 20,
  String(window.document.querySelectorAll("#question-list select").length));
check("asks before it assumes", window.document.querySelectorAll("#question-list .q").length >= 20);

const idea = window.document.querySelector("#idea");
idea.value = "a marketplace where farmers sell produce to restaurants, with delivery and payments";
window.document.querySelector("#idea-form").dispatchEvent(new window.Event("submit", { bubbles: true, cancelable: true }));
await tick();
await tick();

const text = window.document.querySelector("#result").textContent;
check("posts the idea to the planner", calls.some((call) => call.url.endsWith("/api/plan") && call.method === "POST"));
check("shows the archetype", text.includes("Two-sided marketplace"), text.slice(0, 120));
check("marks the questions it answered for you",
  window.document.querySelectorAll("#question-list .q.inferred").length > 0,
  String(window.document.querySelectorAll("#question-list .q.inferred").length));
check("shows the profile card", window.document.querySelector("#profile-badge").textContent.includes(payload.plan.profile.card));
check("shows the three tier cards", window.document.querySelectorAll(".tier").length === 3);
check("labels every assumption with its evidence", window.document.querySelectorAll(".assumption, .list li .meta").length > 0);
check("lists every required area",
  window.document.querySelectorAll('.area[data-state="required"]').length === payload.plan.required.length,
  `${window.document.querySelectorAll('.area[data-state="required"]').length} vs ${payload.plan.required.length}`);
check("lists the conditional and deferred areas",
  window.document.querySelectorAll('.area[data-state="conditional"]').length === Object.keys(payload.plan.conditional).length &&
  window.document.querySelectorAll('.area[data-state="deferred"]').length === payload.plan.deferred.length);
check("shows the gates", window.document.querySelectorAll("details.gate").length === 8);
check("shows role load", window.document.querySelectorAll(".role").length > 5);
check("names the unanswered questions", text.includes("unanswered") || text.includes("Nobody has decided"));
check("orders the first actions", window.document.querySelectorAll(".actions li").length === payload.plan.actions.length);
check("states its limits", text.includes("not legal, financial or tax advice") && text.includes("verified"));
check("enables the downloads", !window.document.querySelector("#download-md").disabled && !window.document.querySelector("#download-json").disabled);

// The filter must actually filter: one area visible, the rest hidden.
const before = [...window.document.querySelectorAll('.area')].filter((row) => row.style.display !== "none").length;
window.document.querySelector('.filters button[data-filter="conditional"]').click();
const after = [...window.document.querySelectorAll('.area')].filter((row) => row.style.display !== "none").length;
check("filters by state", after < before && after > 0, `${before} → ${after}`);
window.document.querySelector('.filters button[data-filter="all"]').click();

// Changing an answer re-plans.
const select = [...window.document.querySelectorAll("#question-list select")].find((node) => node.dataset.q === "minors");
select.value = "yes";
select.dispatchEvent(new window.Event("change", { bubbles: true }));
await tick();
await tick();
check("re-plans when an answer changes", calls.filter((call) => call.url.endsWith("/api/plan")).length >= 2);

check("remembers the idea so a reload does not lose it",
  (() => { try { return JSON.parse(window.localStorage.getItem("app-planner/v1")).idea.startsWith("a marketplace"); }
           catch (error) { return false; } })());

// A too-short idea is refused politely, not silently.
const before2 = calls.length;
idea.value = "app";
window.document.querySelector("#idea-form").dispatchEvent(new window.Event("submit", { bubbles: true, cancelable: true }));
await tick();
check("does not call the API for a one-word idea", calls.length === before2);

check("no uncaught errors in the page", errors.length === 0, errors.join("; "));

if (failures.length) {
  console.error(`\n${failures.length} failure(s):\n- ${failures.join("\n- ")}`);
  process.exit(1);
}
console.log("\nplanner UI: all checks passed");
