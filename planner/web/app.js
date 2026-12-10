/* App planner UI. All reasoning happens on the server; this file only renders what the engine says. */
(() => {
  "use strict";

  const $ = (sel) => document.querySelector(sel);
  const ideaEl = $("#idea");
  const listEl = $("#question-list");
  const resultEl = $("#result");
  const emptyEl = $("#empty");
  const statusEl = $("#status");
  const badgeEl = $("#profile-badge");

  const state = { answers: {}, plan: null, lastIdea: "", questions: [], areas: {}, busy: false, seq: 0 };
  const STORE = "app-planner/v1";

  const remember = () => {
    try {
      localStorage.setItem(STORE, JSON.stringify({ idea: ideaEl.value.trim(), answers: state.answers }));
    } catch (error) {
      /* private mode or storage full: a plan that cannot be remembered still works */
    }
  };

  const recall = () => {
    try {
      const saved = JSON.parse(localStorage.getItem(STORE) || "null");
      if (saved && typeof saved.idea === "string" && saved.idea.split(/\s+/).length >= 3) {
        ideaEl.value = saved.idea;
        state.answers = saved.answers && typeof saved.answers === "object" ? saved.answers : {};
        return true;
      }
    } catch (error) {
      /* ignore a corrupt entry rather than refusing to start */
    }
    return false;
  };

  const esc = (value) =>
    String(value ?? "").replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));

  const setStatus = (text, isError = false) => {
    statusEl.textContent = text;
    statusEl.className = "status" + (isError ? " error" : "");
  };

  const labelFor = (question, value) => {
    const option = (question?.options || []).find((o) => o.value === value);
    return option ? option.label : value;
  };

  // ───────────────────────────────────────────────────────── questions

  async function loadQuestions() {
    const response = await fetch("/api/questions");
    const data = await response.json();
    state.questions = data.questions;
    renderQuestions();
  }

  function renderQuestions() {
    if (!state.questions.length) return;
    const inferred = state.plan?.inferred || {};
    const unanswered = state.questions.filter((q) => !inferred[q.id] && !state.answers[q.id]);
    const inferredList = state.questions.filter((q) => inferred[q.id] && !state.answers[q.id]);
    const answered = state.questions.filter((q) => state.answers[q.id]);

    const row = (q, kind) => {
      const current = state.answers[q.id] || (kind === "inferred" ? inferred[q.id].value : "");
      const options = q.options
        .map((o) => `<option value="${esc(o.value)}"${o.value === current ? " selected" : ""}>${esc(o.label)}</option>`)
        .join("");
      const hint =
        kind === "inferred"
          ? `<div class="q-why">read from <b>“${esc(inferred[q.id].evidence)}”</b> — ${esc(q.why)}</div>`
          : kind === "answered"
          ? `<div class="q-why">you chose this — ${esc(q.why)}</div>`
          : "";
      return `<div class="q${kind === "inferred" ? " inferred" : ""}">
        <div class="q-top"><span class="q-text">${esc(q.text)}</span><span class="q-id">${esc(q.id)}</span></div>
        <select data-q="${esc(q.id)}" aria-label="${esc(q.text)}">
          <option value="">${kind === "inferred" ? "keep the inferred answer" : "not answered yet"}</option>
          ${options}
        </select>
        ${hint}
      </div>`;
    };

    const parts = [];
    if (unanswered.length) {
      parts.push(`<div class="qgroup">Nobody can infer these — ${unanswered.length}</div>`);
      parts.push(unanswered.map((q) => row(q, "open")).join(""));
    }
    if (inferredList.length) {
      parts.push(`<div class="qgroup">Read from your wording — ${inferredList.length}</div>`);
      parts.push(inferredList.map((q) => row(q, "inferred")).join(""));
    }
    if (answered.length) {
      parts.push(`<div class="qgroup">You decided — ${answered.length}</div>`);
      parts.push(answered.map((q) => row(q, "answered")).join(""));
    }
    listEl.innerHTML = parts.join("");
  }

  listEl.addEventListener("change", (event) => {
    const select = event.target.closest("select[data-q]");
    if (!select) return;
    const qid = select.dataset.q;
    if (select.value) state.answers[qid] = select.value;
    else delete state.answers[qid];
    remember();
    plan({ immediate: true });
  });

  // ────────────────────────────────────────────────────────────── plan

  async function plan({ immediate = false } = {}) {
    const idea = ideaEl.value.trim();
    if (idea.split(/\s+/).filter(Boolean).length < 3) {
      if (!idea) {
        resultEl.hidden = true;
        emptyEl.hidden = false;
        badgeEl.hidden = true;
        setStatus("");
      }
      return;
    }
    if (!immediate) {
      clearTimeout(plan._timer);
      plan._timer = setTimeout(() => plan({ immediate: true }), 550);
      return;
    }
    const mine = ++state.seq;
    state.busy = true;
    setStatus("Planning…");
    try {
      const response = await fetch("/api/plan", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ idea, answers: state.answers }),
      });
      const data = await response.json();
      if (mine !== state.seq) return;
      if (!response.ok) {
        setStatus(data.error || "The planner refused that input.", true);
        return;
      }
      state.plan = data.plan;
      state.areas = data.areas;
      state.markdown = data.markdown;
      state.lastIdea = idea;
      render(data.plan, data.areas);
      renderQuestions();
      emptyEl.hidden = true;
      resultEl.hidden = false;
      badgeEl.hidden = false;
      badgeEl.textContent = `${data.plan.profile.card} · ${data.plan.counts.required} areas`;
      setStatus(`Planned ${new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}`);
      remember();
      $("#download-md").disabled = false;
      $("#download-json").disabled = false;
    } catch (error) {
      if (mine === state.seq) setStatus(`Could not reach the planner: ${error.message}`, true);
    } finally {
      if (mine === state.seq) state.busy = false;
    }
  }

  // ─────────────────────────────────────────────────────────── render

  const tag = (text, kind) => `<span class="tag tag-${kind}">${esc(text)}</span>`;

  function hero(plan) {
    const a = plan.archetype;
    const confidence = a.confidence.level;
    const label = { good: "clear match", ambiguous: "close call", none: "no match" }[confidence] || confidence;
    const candidates = a.candidates.slice(1, 3).map((c) => c.name).join(", ");
    return `<div class="hero">
      <div class="eyebrow">Nearest archetype</div>
      <h1>${esc(a.name || "Unclassified idea")}</h1>
      <p class="family">${esc(a.family || "No family matched")}${candidates ? ` · also considered ${esc(candidates)}` : ""}</p>
      <div class="confidence"><span class="dot ${esc(confidence)}"></span>${esc(label)} — ${esc(a.confidence.note || "")}</div>
      ${a.classic_failure ? `<p class="failure"><b>The classic failure of this shape:</b> ${esc(a.classic_failure)}.</p>` : ""}
    </div>`;
  }

  function tiers(plan) {
    const names = { complexity: "Complexity", assurance: "Assurance", purpose: "Purpose depth" };
    const cards = ["complexity", "assurance", "purpose"].map((key) => {
      const axis = plan.profile[key];
      const prior = axis.archetype_tier && axis.archetype_tier !== axis.tier
        ? `<div class="tier-prior">archetype typically ${esc(axis.archetype_tier)}</div>` : "";
      return `<div class="tier">
        <div class="tier-name">${names[key]}</div>
        <div class="tier-value">${esc(axis.tier)}</div>
        <div class="tier-why">${esc(axis.reasons.join("; "))}</div>
        ${prior}
      </div>`;
    }).join("");
    const notes = ["complexity", "assurance", "purpose"].filter((k) => plan.profile[k].note)
      .map((k) => `<p class="note">${esc(plan.profile[k].note)}</p>`).join("");
    return `<section class="section">
      <div class="section-head"><h2>How demanding it is</h2><span class="counts">${esc(plan.profile.card)}</span></div>
      <div class="tiers">${cards}</div>${notes}
    </section>`;
  }

  function assumptionList(plan) {
    const rows = Object.entries(plan.inferred).map(([qid, info]) => {
      const q = plan.questions.find((item) => item.id === qid);
      return `<li><b>${esc(q ? q.text : qid)}</b> → ${esc(labelFor(q, info.value))}
        <span class="meta">from “${esc(info.evidence)}”</span></li>`;
    });
    if (!rows.length) return "";
    return `<section class="section">
      <div class="section-head"><h2>Assumed from your wording</h2><span class="counts">${rows.length}</span></div>
      <p class="lede">Each of these moved the plan. Change one on the left and it re-plans.</p>
      <ul class="list">${rows.join("")}</ul>
    </section>`;
  }

  function scope(plan, areas) {
    const all = [
      ...plan.required.map((id) => ({ id, state: "required" })),
      ...Object.keys(plan.conditional).map((id) => ({ id, state: "conditional" })),
      ...plan.deferred.map((id) => ({ id, state: "deferred" })),
    ];
    const byLayer = new Map();
    for (const item of all) {
      const area = areas[item.id];
      if (!area) continue;
      if (!byLayer.has(area.layer)) byLayer.set(area.layer, []);
      byLayer.get(area.layer).push(item);
    }
    const layers = [...byLayer.keys()].sort((a, b) => a - b).map((layer) => {
      const rows = byLayer.get(layer).map(({ id, state }) => {
        const area = areas[id];
        const flags = [];
        if (plan.focus.includes(id)) flags.push(tag("carries the product", "focus"));
        if (plan.light.includes(id)) flags.push(tag("brief is fine", "quiet"));
        flags.push(tag(state, state));
        const why = state === "required"
          ? (plan.reasons[id] || []).join("; ")
          : state === "conditional"
          ? (plan.conditional[id] || []).join("; ")
          : `would come back if ${plan.deferred_triggers[id] || "circumstances change"}`;
        return `<div class="area" data-state="${esc(state)}" data-text="${esc(`${id} ${area.title} ${why}`.toLowerCase())}">
          <div class="area-id">${esc(id)}</div>
          <div>
            <div class="area-title">${esc(area.title)}${flags.join("")}</div>
            <div class="area-why">${esc(why)}</div>
            <div class="area-req"><b>Must</b>${esc(area.requirement)}</div>
            <div class="area-evidence"><b>Proves it</b>${esc(area.evidence)}</div>
          </div>
          <div class="area-owner">${esc(area.roleLabel)}</div>
        </div>`;
      }).join("");
      return `<div class="layer-title">Layer ${layer} · ${esc(areas[byLayer.get(layer)[0].id].layerName)}</div>${rows}`;
    }).join("");

    return `<section class="section">
      <div class="section-head"><h2>What applies</h2>
        <span class="counts">${plan.counts.required} required · ${plan.counts.conditional} conditional · ${plan.counts.deferred} deferred</span>
      </div>
      <p class="lede">A required area is not a task to tick; it is a question the plan must be able to answer with
        evidence before the gate that needs it. “Brief is fine” lowers the depth at this complexity, not the obligation.</p>
      <div class="filters">
        <button type="button" data-filter="all" aria-pressed="true">All</button>
        <button type="button" data-filter="required" aria-pressed="false">Required</button>
        <button type="button" data-filter="conditional" aria-pressed="false">Conditional</button>
        <button type="button" data-filter="deferred" aria-pressed="false">Deferred</button>
        <input type="search" id="scope-search" placeholder="Filter by id, area or reason" aria-label="Filter areas">
      </div>
      <div id="scope-body">${layers}</div>
    </section>`;
  }

  function gates(plan) {
    const items = plan.gates.map((gate, index) => {
      const open = index === 0 ? " open" : "";
      const rows = gate.rows.map((row) => {
        const caveat = row.status_kind === "standard" ? "" : `<div class="blocked">${esc(row.status)}</div>`;
        return `<div class="gate-row">
        <div class="req">${esc(row.required)}</div>
        <div><div class="ev">${esc(row.evidence)}</div>${caveat}</div>
      </div>`;
      }).join("");
      return `<details class="gate"${open}>
        <summary><span class="gate-id">${esc(gate.id)}</span>
          <span class="gate-title">${esc(gate.title)}</span>
          <span class="gate-q">${esc(gate.question)}</span></summary>
        <div class="gate-body">${rows}</div>
      </details>`;
    }).join("");
    return `<section class="section">
      <div class="section-head"><h2>Gates</h2><span class="counts">${plan.gates.length} gates · evidence, not dates</span></div>
      <p class="lede">A gate opens when its evidence exists and someone can point at it. A date is not evidence.</p>
      ${items}
    </section>`;
  }

  function roles(plan) {
    const top = plan.roles.slice(0, 12);
    const max = Math.max(...top.map((r) => r.share), 1);
    const bars = top.map((role) => `<div class="role">
      <div>${esc(role.role)}</div>
      <div class="role-bar"><span style="width:${Math.round((role.share / max) * 100)}%"></span></div>
      <div class="role-share">${role.share}%</div>
    </div>`).join("");
    const gaps = plan.coverage.gaps.length
      ? `<p class="note"><b>Nobody is accountable for:</b> ${esc(plan.coverage.gaps.join(", "))}.
         Engage a role, accept the risk in writing, or cut the scope that assumes it.</p>` : "";
    return `<section class="section">
      <div class="section-head"><h2>Who owns it</h2><span class="counts">${plan.roles.length} of 53 roles</span></div>
      <p class="lede">Share of required areas each role is accountable for — a load warning, not a headcount.</p>
      ${bars}${gaps}
    </section>`;
  }

  function risksAndUnknowns(plan) {
    const risks = plan.risks.slice(0, 8).map((risk) => `<li><b>${esc(risk.area)}</b> ${esc(risk.risk)}</li>`).join("");
    const unknownCount = plan.unknowns.length;
    const unknowns = plan.unknowns.slice(0, 8).map((unknown) => `<li><b>${esc(unknown.question)}</b>
      <span class="meta">${esc(unknown.how_to_resolve)}</span></li>`).join("");
    return `<section class="section">
      <div class="section-head"><h2>Risks and open questions</h2>
        <span class="counts">${unknownCount} unanswered</span></div>
      <div class="two">
        <div><div class="layer-title">What usually goes wrong</div><ul class="list">${risks}</ul></div>
        <div><div class="layer-title">Nobody has decided</div>
          <ul class="list">${unknowns}</ul>
          ${unknownCount > 8 ? `<p class="note">${unknownCount - 8} more are in the downloaded plan, each with how to close it.</p>` : ""}
        </div>
      </div>
    </section>`;
  }

  function actions(plan) {
    const items = plan.actions.map((action) => `<li>
      <div>
        <div class="a-title">${esc(action.area)} ${esc(action.title)}</div>
        <div class="a-body">${esc(action.action)}</div>
        <div class="a-meta">${esc(action.gate)} · owner ${esc(action.owner || "unassigned")}</div>
      </div>
    </li>`).join("");
    return `<section class="section">
      <div class="section-head"><h2>First actions, in order</h2><span class="counts">${plan.actions.length} of ${plan.counts.required}</span></div>
      <ol class="actions">${items}</ol>
    </section>`;
  }

  function render(plan, areas) {
    resultEl.innerHTML = [
      hero(plan),
      tiers(plan),
      assumptionList(plan),
      scope(plan, areas),
      gates(plan),
      roles(plan),
      risksAndUnknowns(plan),
      actions(plan),
      `<div class="foot">
        <p>Areas, gates and rules are read from <code>app-planning/MASTER.md</code>, <code>GATES.md</code> and
        <code>ASSESSMENT.md</code>. Every repository named was checked on ${esc(plan.coverage.verified)}; nothing
        here was fetched from the internet.</p>
        <p>The planner states no market fact, competitor, price or user count — it has no data for those.
        This is engineering and product guidance, not legal, financial or tax advice. GDPR and the Nigeria Data
        Protection Act 2023 are named where they apply; a lawyer decides what binds you.</p>
      </div>`,
    ].join("");
    wireFilters();
  }

  function wireFilters() {
    const body = $("#scope-body");
    const search = $("#scope-search");
    if (!body) return;
    let mode = "all";
    const apply = () => {
      const needle = (search?.value || "").trim().toLowerCase();
      body.querySelectorAll(".area").forEach((row) => {
        const stateOk = mode === "all" || row.dataset.state === mode;
        const textOk = !needle || row.dataset.text.includes(needle);
        row.style.display = stateOk && textOk ? "" : "none";
      });
      body.querySelectorAll(".layer-title").forEach((title) => {
        let node = title.nextElementSibling;
        let visible = false;
        while (node && !node.classList.contains("layer-title")) {
          if (node.classList.contains("area") && node.style.display !== "none") visible = true;
          node = node.nextElementSibling;
        }
        title.style.display = visible ? "" : "none";
      });
    };
    document.querySelectorAll(".filters button[data-filter]").forEach((button) => {
      button.addEventListener("click", () => {
        mode = button.dataset.filter;
        document.querySelectorAll(".filters button[data-filter]").forEach((other) =>
          other.setAttribute("aria-pressed", String(other === button)));
        apply();
      });
    });
    search?.addEventListener("input", apply);
  }

  // ─────────────────────────────────────────────────────── downloading

  $("#download-md").addEventListener("click", (event) => {
    event.preventDefault();
    if (!state.markdown) return;
    const safe = state.lastIdea.toLowerCase().replace(/[^a-z0-9]+/g, "-").slice(0, 50) || "plan";
    const blob = new Blob([state.markdown], { type: "text/markdown" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${safe}-plan.md`;
    link.click();
    URL.revokeObjectURL(url);
  });

  $("#download-json").addEventListener("click", (event) => {
    event.preventDefault();
    if (!state.plan) return;
    const safe = state.lastIdea.toLowerCase().replace(/[^a-z0-9]+/g, "-").slice(0, 50) || "plan";
    const blob = new Blob([JSON.stringify(state.plan, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${safe}-plan.json`;
    link.click();
    URL.revokeObjectURL(url);
  });

  // ─────────────────────────────────────────────────────────── events

  $("#idea-form").addEventListener("submit", (event) => {
    event.preventDefault();
    plan({ immediate: true });
  });

  ideaEl.addEventListener("input", () => plan());

  document.querySelectorAll(".chip[data-idea]").forEach((chip) => {
    chip.addEventListener("click", () => {
      ideaEl.value = chip.dataset.idea;
      state.answers = {};
      plan({ immediate: true });
    });
  });

  const restored = recall();
  loadQuestions()
    .then(() => {
      if (restored) plan({ immediate: true });
    })
    .catch((error) => setStatus(`Could not load questions: ${error.message}`, true));
})();
