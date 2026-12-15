/* The planner app. Server-rendered JSON in, DOM out; no framework, no build step. */
(() => {
  "use strict";

  const state = {
    clarify: {},
    config: null, user: null, projects: [], project: null, versions: [], version: null,
    data: null, section: "overview", questions: [], answers: {}, job: null, toast: null,
    authMode: "login", busy: false,
  };

  const root = document.getElementById("root");
  const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));
  const tags = (ids) => (ids || []).length
    ? `<span class="areas">${ids.map((id) => `<button class="area-tag" data-action="area" data-area="${esc(id)}" title="What the framework requires here">${esc(id)}</button>`).join("")}</span>`
    : "";
  const list = (items, ordered = false) => {
    const rows = (items || []).filter(Boolean);
    if (!rows.length) return "";
    const tag = ordered ? "ol" : "ul";
    return `<${tag}>${rows.map((item) => `<li>${esc(item)}</li>`).join("")}</${tag}>`;
  };
  const para = (text) => (text ? `<p>${esc(text)}</p>` : "");

  // ── transport ──────────────────────────────────────────────
  async function api(path, options = {}) {
    const init = { method: options.method || "GET", headers: {}, credentials: "same-origin" };
    if (options.body !== undefined) {
      init.headers["content-type"] = "application/json";
      init.body = JSON.stringify(options.body);
    }
    const response = await fetch(path, init);
    const data = await response.json().catch(() => ({ error: `unexpected response (${response.status})` }));
    if (response.status === 401 && state.user && path !== "/api/me") {
      // The cookie expired or was revoked mid-session. Keep the page honest instead of showing a
      // toast that says "sign in" where there is no form.
      state.user = null;
      toast("Your session ended. Sign in again; nothing was lost.", true);
      location.hash = "#/signin";
    }
    if (!response.ok) throw new Error(data.error || `request failed (${response.status})`);
    return data;
  }

  function toast(message, bad = false) {
    document.querySelectorAll(".toast").forEach((node) => node.remove());
    const status = document.getElementById("status");
    if (status) status.textContent = message;  // announced once, not the whole page on every render
    const node = document.createElement("div");
    node.className = "toast" + (bad ? " bad" : "");
    node.textContent = message;
    document.body.appendChild(node);
    setTimeout(() => node.remove(), bad ? 6000 : 2600);
  }

  function download(name, text, type = "text/markdown") {
    const blob = new Blob([text], { type });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = name;
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
  }

  // The idea typed on the landing page survives the sign-up wall: nobody wants to type it twice.
  const sessionIdea = () => { try { return sessionStorage.getItem("planner.idea") || ""; } catch { return ""; } };
  const keepIdea = (idea) => { try { sessionStorage.setItem("planner.idea", idea); } catch { /* private mode */ } };
  const takeIdea = () => { const idea = sessionIdea(); try { sessionStorage.removeItem("planner.idea"); } catch { /* ignore */ } return idea; };

  const slug = (text) => (text || "plan").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 48) || "plan";
  const installed = () => window.matchMedia?.("(display-mode: standalone)")?.matches || /Android/i.test(navigator.userAgent);
  const number = (value) => parseInt(value, 10) || 0;
  // "which page am I looking at?" should be answerable from the page itself.
  const buildTag = () => state.config?.build
    ? `build ${esc(state.config.build.replace("T", " ").replace("+00:00", " UTC"))}` : "";
  const buildLine = () => (buildTag() ? `${buildTag()} · ` : "");

  // ── router ─────────────────────────────────────────────────
  function route() {
    focusHeading();
    const hash = location.hash.replace(/^#/, "") || "/";
    const parts = hash.split("/").filter(Boolean);
    if (parts[0] === "signin") { state.authMode = "login"; return viewAuth(); }
    if (parts[0] === "signup") { state.authMode = "register"; return viewAuth(); }
    if (parts[0] === "pricing") return viewPricing();
    if (parts[0] === "skills") return viewSkills();
    if (parts[0] === "account") return viewAccount();
    if (parts[0] === "p" && parts[1]) {
      if (!state.user) return goSignIn();
      return openProject(parts[1], parts[3] || null, parts[5] || "overview");
    }
    if (!state.user) return viewLanding();
    return viewWorkspace();
  }

  // A link into a project should survive the sign-in wall. Stored per tab, used once, and never
  // trusted as a URL: only an in-app hash is accepted when we send the browser back.
  function goSignIn() {
    const here = location.hash;
    if (here && here !== "#/signin" && here !== "#/signup") {
      try { sessionStorage.setItem("planner.returnTo", here); } catch { /* private mode */ }
    }
    location.hash = "#/signin";
  }

  function takeReturnTo() {
    let target = "#/";
    try {
      const stored = sessionStorage.getItem("planner.returnTo") || "";
      if (/^#\/(p\/|account|skills|pricing)/.test(stored)) target = stored;
      sessionStorage.removeItem("planner.returnTo");
    } catch { /* private mode */ }
    return target;
  }

  function focusHeading() {
    setTimeout(() => {
      const heading = document.querySelector("#root h1, #root h2");
      if (!heading) return;
      heading.setAttribute("tabindex", "-1");
      try { heading.focus({ preventScroll: true }); } catch { heading.focus(); }
    }, 0);
  }

  // ── chrome ─────────────────────────────────────────────────
  function shellNav() {
    const shell = state.config?.shell || {};
    const catalogue = shell.catalogue_url || "";
    return {
      name: shell.planner || "AI Skills Planner",
      catalogue,
      footer: shell.footer || [],
      tagline: shell.tagline || "",
      product: shell.name || "AI Skills",
    };
  }

  function siteFooter() {
    const shell = shellNav();
    if (!shell.footer.length) return "";
    const columns = shell.footer.map((group) => `
      <nav class="foot-col" aria-label="${esc(group.heading)}">
        <h2>${esc(group.heading)}</h2>
        ${(group.links || []).map((link) => `<a href="${esc(link.href)}">${esc(link.label)}</a>`).join("")}
      </nav>`).join("");
    return `
      <footer class="site-footer">
        <div class="foot-inner">
          <div class="foot-brand">
            <strong>${esc(shell.product)}</strong>
            <p>${esc(shell.tagline)}</p>
            <p class="fine">Catalogue verified and offline-first; plans live in your account, not in an ad profile.</p>
          </div>
          ${columns}
        </div>
        <p class="foot-legal fine">© 2026 CyberElias TechPros · Code MIT · Content CC BY 4.0</p>
      </footer>`;
  }

  function chrome(inner) {
    const user = state.user;
    const entitlement = user?.entitlements || {};
    const credits = entitlement.tier === "pro" ? "Pro" : `${entitlement.credits ?? 0} AI credits`;
    const shell = shellNav();
    return `
      <div class="top">
        <a class="brand" href="#/"><span class="mark">◲</span> ${esc(shell.name)}</a>
        <span class="grow"></span>
        ${shell.catalogue ? `<a class="ghost small" href="${esc(shell.catalogue)}" style="text-decoration:none;padding:6px 10px;border:1px solid var(--line);border-radius:8px;margin-right:8px">Catalogue</a>` : ""}
        <a class="ghost small" href="#/skills" style="text-decoration:none;padding:6px 10px;border:1px solid var(--line);border-radius:8px;margin-right:8px">Skills</a>
        <span class="build">${buildTag()}</span>
        ${user ? `<span class="pill ${entitlement.tier === "pro" ? "pro" : ""}">${esc(credits)}</span>
                  <span class="who">${esc(user.email)}</span>
                  <a class="ghost small" href="#/account" style="text-decoration:none;padding:6px 10px;border:1px solid var(--line);border-radius:8px;margin-right:6px">Account</a>
                  <button class="ghost small" data-action="pricing">Plan</button>
                  <button class="ghost small" data-action="logout">Sign out</button>`
                : `<a class="ghost small" href="#/pricing" style="text-decoration:none;padding:6px 10px;border:1px solid var(--line);border-radius:8px">Pricing</a>
                   <a class="ghost small" href="#/signin" style="text-decoration:none;padding:6px 10px;border:1px solid var(--line);border-radius:8px">Sign in</a>`}
      </div>
      ${inner}
      ${siteFooter()}`;
  }

  // ── account ────────────────────────────────────────────────
  async function viewAccount() {
    if (!state.user) { goSignIn(); return; }
    root.innerHTML = chrome(`
      <div class="landing">
        <div class="hero">
          <div class="eyebrow">Your account</div>
          <h1>${esc(state.user.email)}</h1>
          <p class="lede">Your plans are yours: take the whole file with you, or delete the account and
            everything in it. No email to support, no retention you did not ask for.</p>
          ${state.user.email_verified
            ? '<p class="form-note">Email confirmed. Password resets and sign-off notices can reach you.</p>'
            : `<p class="form-note">This email is not confirmed yet, so a password-reset link may not reach you.
                 <button class="link" data-action="resend-verification">Send the confirmation link again</button></p>`}
        </div>
        <div class="section">
          <h2>What happens to your data</h2>
          <p>Deleting removes the account, its projects, every plan version, comments, invitations,
            share links and the decisions recorded against them. It is immediate and cannot be undone.</p>
          <div class="actions-row">
            <button class="ghost" data-action="export-account">Download my data (JSON)</button>
          </div>
          <div id="account-usage" class="meta-line"></div>
        </div>
        <div class="section">
          <h2>Change the email</h2>
          <p>The new address has to be confirmed before it can receive a password-reset link.</p>
          <div class="q"><label for="account-new-email">New email</label>
            <input id="account-new-email" type="email" autocomplete="email" placeholder="${esc(state.user.email)}"></div>
          <div class="q"><label for="account-email-password">Your password</label>
            <input id="account-email-password" type="password" autocomplete="current-password"></div>
          <div class="actions-row"><button class="ghost" data-action="change-email">Change email</button></div>
        </div>
        <div class="section">
          <h2>Change the password</h2>
          <p>Every other signed-in session ends; this one keeps working.</p>
          <div class="q"><label for="account-current-password">Current password</label>
            <input id="account-current-password" type="password" autocomplete="current-password"></div>
          <div class="q"><label for="account-new-password">New password</label>
            <input id="account-new-password" type="password" autocomplete="new-password"></div>
          <div class="actions-row"><button class="ghost" data-action="change-password">Change password</button></div>
        </div>
        <div class="section">
          <h2>Where you are signed in</h2>
          <p>Every device holding a session on this account. If one is not yours, end it — and change
            the password, because that ends all of them.</p>
          <div id="account-sessions" class="sessions">Loading the list…</div>
          <div class="actions-row">
            <button class="ghost" data-action="revoke-others">Sign out everywhere else</button>
          </div>
        </div>
        <div class="section">
          <h2>Delete this account</h2>
          <div class="q"><label for="account-password">Your password</label>
            <input id="account-password" type="password" autocomplete="current-password"></div>
          <div class="q"><label for="account-confirm">Type delete to confirm</label>
            <input id="account-confirm" type="text" placeholder="delete"></div>
          <div class="actions-row">
            <button class="bad" data-action="delete-account">Delete everything</button>
            <span class="hint">The password is the proof it is you, not the session.</span>
          </div>
        </div>
      </div>`);
    try {
      const usage = await api("/api/account/usage");
      const box = document.getElementById("account-usage");
      if (box) {
        const totals = {};
        (usage.days || []).forEach((row) => { totals[row.kind] = (totals[row.kind] || 0) + row.count; });
        box.textContent = Object.keys(totals).length
          ? `Counted on this account: ${Object.entries(totals).map(([kind, count]) => `${count} ${kind}`).join(", ")}.`
          : "Nothing counted yet.";
      }
    } catch { /* usage is a nicety, not a reason to break the page */ }
    try {
      const data = await api("/api/account/sessions");
      const box = document.getElementById("account-sessions");
      if (box) {
        const rows = data.sessions || [];
        box.innerHTML = rows.length ? rows.map((row) => `
          <div class="session-row">
            <div>
              <strong>${esc(deviceLabel(row.agent))}</strong>${row.current ? ' <span class="pill">this device</span>' : ""}
              <div class="hint">${esc(row.ip || "address unknown")} · signed in ${esc((row.created_at || "").slice(0, 16).replace("T", " "))} · ends ${esc((row.expires_at || "").slice(0, 10))}</div>
            </div>
            <button class="ghost small" data-action="revoke-session" data-id="${esc(row.id)}">${row.current ? "Sign out" : "End this session"}</button>
          </div>`).join("") : "<p class=\"hint\">No active sessions.</p>";
      }
    } catch { /* the list is a nicety too; the page still works */ }
  }

  // A user-agent string is a fingerprint, not a name; translate the common ones and show the rest.
  function deviceLabel(agent) {
    const text = String(agent || "");
    const browser = /Firefox\//.test(text) ? "Firefox" : /Edg\//.test(text) ? "Edge"
      : /Chrome\//.test(text) ? "Chrome" : /Safari\//.test(text) ? "Safari" : /curl\//.test(text) ? "curl" : "A browser";
    const system = /Android/i.test(text) ? "Android" : /iPhone|iPad/i.test(text) ? "iOS"
      : /Windows/i.test(text) ? "Windows" : /Mac OS X/i.test(text) ? "macOS"
      : /Linux/i.test(text) ? "Linux" : "";
    return system ? `${browser} on ${system}` : browser;
  }

  // ── skills ─────────────────────────────────────────────────
  async function viewSkills() {
    if (!state.skillAtlas) {
      try { state.skillAtlas = await api("/api/skills"); } catch (error) { state.skillAtlas = { error: error.message }; }
    }
    const atlas = state.skillAtlas || {};
    const backgrounds = Object.entries(atlas.backgrounds || {}).map(([id, why]) => ({ id, why }));
    const goals = Object.entries(atlas.goals || {}).map(([id, why]) => ({ id, why }));
    const option = (item) => `<option value="${esc(item.id)}" title="${esc(item.why)}">${esc(item.id.replace("-", " "))}</option>`;
    root.innerHTML = chrome(`
      <div class="landing">
        <div class="hero">
          <div class="eyebrow">${atlas.skills ? `${atlas.skills.length} skills · ${atlas.repositories} repositories · verified ${esc(atlas.verified_on)}` : "AI skill atlas"}</div>
          <h1>What do you want to be able to do?</h1>
          <p class="lede">Three honest inputs — where you are, what it is for, and how many hours a week you
            actually have — and you get a path: what to learn, in what order, with repositories, and what
            to skip. Deterministic, no model, nothing to sign up for.</p>
        </div>
        <div class="section">
          <div class="qgrid" style="grid-template-columns:repeat(auto-fit,minmax(180px,1fr))">
            <div class="q"><label for="skill-background">Where you are starting</label>
              <select id="skill-background">${backgrounds.map(option).join("")}</select></div>
            <div class="q"><label for="skill-goal">What it is for</label>
              <select id="skill-goal">${goals.map(option).join("")}</select></div>
            <div class="q"><label for="skill-hours">Hours a week</label>
              <input id="skill-hours" type="number" min="1" max="60" value="6"></div>
            <div class="q"><label for="skill-language">Prefer repositories in</label>
              <select id="skill-language"><option value="">no preference</option>
                <option>Python</option><option>TypeScript</option><option>Go</option><option>C++</option></select></div>
          </div>
          <div class="actions-row" style="margin-top:10px">
            <button class="primary" data-action="skill-path">Build my path</button>
            <span class="hint">A repository in a path is a listing, not an endorsement — licences are as GitHub reports them.</span>
          </div>
          <div id="skill-path"></div>
        </div>
      </div>`);
    if (state.skillPath) document.getElementById("skill-path").innerHTML = skillPathHtml(state.skillPath, atlas);
  }

  function skillPathHtml(path, atlas) {
    if (!path || !path.phases) return `<div class="banner">${esc(path?.error || "no path")}</div>`;
    return `<div class="delta"><strong>${esc(path.weeks)} weeks at ${esc(path.hours_per_week)} hours a week</strong>
        <span class="meta-line">about ${esc(path.hours)} hours · mostly ${esc(path.language)} · atlas verified ${esc(path.verified_on)}</span>
        <div class="meta-line">${path.notes.map((note) => esc(note)).join(" ")}</div>
        <div><button class="ghost small" data-action="skill-download">Download this path</button></div></div>
      ${path.phases.map((phase) => `<div class="section" style="padding-left:0;padding-right:0">
        <h2>${esc(phase.name)} · ${esc(phase.weeks)} week(s), ${esc(phase.hours)} hours</h2>
        ${phase.skills.map((skill) => `<div class="card" style="margin-bottom:12px">
          <h3 style="margin-top:0">${esc(skill.name)} <span class="meta-line">${esc(skill.hours)}h · ${esc(skill.tier)}</span></h3>
          <p class="meta-line">${esc(skill.why)}</p>
          ${skill.repositories.map((repo) => `<div><a href="${esc(repo.url)}" target="_blank" rel="noopener noreferrer">${esc(repo.repo)}</a>
            <span class="meta-line"> · ${esc(repo.licence)} · ${esc(repo.language || "—")} · ${esc(repo.stars)} stars</span></div>`).join("")}
          ${skill.short ? `<p class="meta-line">${skill.short} short of ten live repositories for this skill — stated, not padded.</p>` : ""}
        </div>`).join("")}
        <p><strong>Do this:</strong> ${esc(phase.project)}</p>
      </div>`).join("")}
      <div class="section" style="padding-left:0;padding-right:0">
        <h3>What to skip for now</h3>
        ${path.skip.map((item) => `<p class="meta-line">${esc(item.name)} (${esc(item.hours)}h) — ${esc(item.why)}</p>`).join("")}
      </div>`;
  }

  async function planSkillsHtml() {
    const box = document.getElementById("plan-skills");
    if (!box || !state.version) return;
    try {
      const data = await api(`/api/versions/${state.version.id}/skills`);
      const live = document.getElementById("plan-skills");
      if (!live) return;
      if (!data.skills?.length) { live.innerHTML = ""; return; }
      live.innerHTML = `<h3>What to learn to build this</h3>
        <p class="meta-line">Ranked by how many of this plan's required areas each skill serves. Atlas verified ${esc(data.verified_on)}.</p>
        ${data.skills.map((skill) => `<div class="card" style="margin-bottom:10px">
          <strong>${esc(skill.name)}</strong> <span class="meta-line">${esc(skill.hours)}h</span>
          <div class="meta-line">serves ${esc(skill.area_titles.join(", "))}</div>
          ${skill.repositories.map((repo) => `<div><a href="${esc(repo.url)}" target="_blank" rel="noopener noreferrer">${esc(repo.repo)}</a>
            <span class="meta-line"> · ${esc(repo.licence)}</span></div>`).join("")}
        </div>`).join("")}
        <p class="meta-line">${esc(data.note)}</p>`;
    } catch { /* a plan without the atlas still works */ }
  }

  // ── landing ────────────────────────────────────────────────
  function viewLanding() {
    root.innerHTML = chrome(`
      <div class="landing">
        <div class="hero">
          <div class="eyebrow">An app idea in · a whole plan out</div>
          <h1>Describe the app.<br>Get the plan you would have spent a month writing.</h1>
          <p class="lede">The planner reads your idea, decides which of 72 planning areas actually apply,
            then writes the whole thing: use cases, scenarios, flows, business model, screens, rules, data,
            system, risks, delivery and metrics — every item tracing back to an area it has to answer.</p>
          <div class="field" style="max-width:640px;text-align:left">
            <label for="landing-idea">What are you building?</label>
            <textarea id="landing-idea" rows="2" maxlength="600"
              placeholder="a marketplace where farmers sell produce to restaurants, with delivery and payments">${esc(sessionIdea() || "")}</textarea>
          </div>
          <div class="actions">
            <button class="primary" data-action="landing-plan">Plan this app</button>
            <a href="/play" style="padding:10px 14px;text-decoration:none;color:var(--ink-soft)">Try it without an account →</a>
          </div>
          <p class="form-note" style="margin-top:10px">A sentence is enough. You answer what you know; the planner infers the rest
            and labels every assumption. Free: three AI-written plans, unlimited framework drafts.</p>
        </div>

        <div class="grid3">
          <div class="card"><div class="step">01</div><h3>It decides what matters</h3>
            <p>A deterministic engine classifies the idea against 85 archetypes, sets complexity, assurance
               and purpose tiers, and fires 24 trigger rules — so a clinic and a CLI get different plans.</p></div>
          <div class="card"><div class="step">02</div><h3>Then it writes it out</h3>
            <p>A model composes the document against that scope: the actors, the happy and failure paths,
               the state names, the screens, the rules, the entities, the targets.</p></div>
          <div class="card"><div class="step">03</div><h3>And it holds you to it</h3>
            <p>Every plan can be reviewed against evidence. A gate opens when the artefact exists — not
               when the date arrives. Plans are deterministic, so two versions can be diffed exactly.</p></div>
        </div>

        <div class="sample">
          <header><strong style="color:var(--ink)">What you get</strong><span>·</span><span>excerpt from a marketplace plan</span></header>
          <div class="body">
            <div>
              <h4>Use case — restaurant places a standing order</h4>
              <ul><li>Actor: restaurant buyer · Goal: reorder this week's produce</li>
                <li>Steps: browse availability → confirm quantities → approve price → pay on delivery</li>
                <li>Failure: a farmer cancels at 06:00 — the buyer is offered a substitute before dispatch</li></ul>
              <h4 style="margin-top:14px">Business</h4>
              <ul><li>Take rate on the transaction, not a subscription</li>
                <li>[assumption] delivery cost per drop below 8% of basket — verify with three real routes</li></ul>
            </div>
            <div>
              <h4>Screens</h4>
              <ul><li>Availability board · empty / loading / stale-price states</li>
                <li>Checkout · payment failure, partial stock, delivery slot</li>
                <li>Dispute · photo evidence, SLA clock, outcome</li></ul>
              <h4 style="margin-top:14px">Risks</h4>
              <ul><li>Liquidity: supply and demand in one postcode — trigger, mitigation, owner</li>
                <li>Disintermediation: buyer and farmer exchange numbers off-platform</li></ul>
            </div>
          </div>
        </div>

        <div class="pricing" id="pricing"></div>
        <div class="footer-note">${buildLine()}The planner is engineering and product guidance, not legal, financial or tax advice.
          It names GDPR and the Nigeria Data Protection Act 2023 where they apply; a lawyer decides what binds you.</div>
      </div>`);
    renderPricingCards(document.getElementById("pricing"));
  }

  // ── auth ───────────────────────────────────────────────────
  function viewAuth() {
    const register = state.authMode === "register";
    root.innerHTML = chrome(`
      <div class="auth">
        <div class="card">
          <div class="tabs">
            <button data-action="auth-mode" data-mode="login" aria-pressed="${!register}">Sign in</button>
            <button data-action="auth-mode" data-mode="register" aria-pressed="${register}">Create account</button>
          </div>
          <form id="auth-form" novalidate>
            <div class="field"><label for="email">Email</label>
              <input id="email" name="email" type="email" autocomplete="email" required></div>
            <div class="field"><label for="password">Password</label>
              <input id="password" name="password" type="password" autocomplete="${register ? "new-password" : "current-password"}" required>
              ${register ? `<div class="form-note">At least 10 characters. Stored as a PBKDF2 hash, never in plain text.</div>` : ""}</div>
            <div class="form-error" id="auth-error"></div>
            <button class="primary" type="submit" style="width:100%">${register ? "Create account" : "Sign in"}</button>
          </form>
          ${register ? "" : '<p class="form-note"><button class="link" data-action="forgot">Forgot your password?</button></p>'}
          <p class="form-note">Free accounts include 3 AI-written plans and unlimited framework drafts.</p>
        </div>
      </div>`);

    document.getElementById("auth-form").addEventListener("submit", async (event) => {
      event.preventDefault();
      const button = event.target.querySelector("button[type=submit]");
      button.disabled = true;
      try {
        const payload = { email: document.getElementById("email").value, password: document.getElementById("password").value };
        const data = await api(register ? "/api/auth/register" : "/api/auth/login", { method: "POST", body: payload });
        state.user = data.user;
        await bootstrap();
        if (register) {
          toast(data.verification_sent
            ? "Account created. Check your email to confirm the address."
            : "Account created. The confirmation mail could not be sent — resend it from Account.");
        }
        location.hash = takeReturnTo();
      } catch (error) {
        document.getElementById("auth-error").textContent = error.message;
      } finally {
        button.disabled = false;
      }
    });
  }

  // ── workspace ──────────────────────────────────────────────
  function viewWorkspace() {
    root.innerHTML = chrome(`
      <div class="app">
        <aside class="side">
          <h2>Projects</h2>
          <div id="project-list">${projectListHtml()}</div>
          <h2>New plan</h2>
          <button class="primary" style="width:100%" data-action="new-project">Describe an app</button>
          <h2>Elsewhere</h2>
          <a href="/play" style="font-size:13px">Open playground</a>
        </aside>
        <main class="main" id="main">
          ${state.projects.length ? `<div class="empty"><h2>Pick a project</h2><p>Or describe a new app — the plan takes about a minute.</p></div>`
            : emptyComposer()}
        </main>
      </div>`);
    wireComposer();
  }

  function projectListHtml() {
    if (!state.projects.length) return `<p class="hint">Nothing yet.</p>`;
    return state.projects.map((project) => `
      <button class="project" data-action="open" data-id="${project.id}" aria-current="${state.project?.id === project.id}">
        <span class="t">${esc(project.title || project.idea)}</span>
        <span class="m">${project.versions ? `${project.versions} version${project.versions > 1 ? "s" : ""}` : "no plan yet"} · ${esc((project.updated_at || "").slice(0, 10))}</span>
      </button>`).join("");
  }

  function emptyComposer() {
    return `<div style="max-width:720px">
      <h1>What are you building?</h1>
      <p class="sub">One or two sentences. What it does, and who it is for. The planner asks the rest.</p>
      <div class="composer" id="composer">${composerHtml()}</div>
    </div>`;
  }

  function composerHtml() {
    return `
      <div class="field">
        <label for="idea">The app</label>
        <textarea id="idea" rows="3" maxlength="600" placeholder="a marketplace where farmers sell produce to restaurants, with delivery and payments"></textarea>
      </div>
      <div id="templates"></div>
      <div class="chips">
        <button data-action="example" data-idea="a marketplace where farmers sell produce to restaurants, with delivery and payments">farm marketplace</button>
        <button data-action="example" data-idea="a mobile app that helps new runners train without injury">running coach</button>
        <button data-action="example" data-idea="internal tool for a support team to manage customer tickets across email and whatsapp">support inbox</button>
        <button data-action="example" data-idea="an AI assistant that answers questions about a company's own documents">documents Q&A</button>
      </div>
      <div class="field" style="margin-top:12px">
        <label for="notes">Anything it must respect? (optional)</label>
        <textarea id="notes" rows="2" maxlength="2000" placeholder="Budget, deadline, regulation, an existing system, a team of two…"></textarea>
      </div>
      <details class="questions">
        <summary>Answer questions yourself (optional — otherwise the planner infers them)</summary>
        <div class="qgrid" id="qgrid">${questionGridHtml()}</div>
      </details>
      <div class="actions-row">
        <button class="primary" id="generate" data-action="generate">Generate plan</button>
        <span class="hint" id="composer-hint">${state.config?.model?.available ? `Written by ${esc(state.config.model.model)}` : "Framework draft — no model configured on this server"}</span>
      </div>
      <div id="progress"></div>`;
  }

  async function loadTemplates() {
    const box = document.getElementById("templates");
    if (!box || state.templates) return;
    try {
      const data = await api("/api/templates");
      state.templates = data.templates || [];
      const live = document.getElementById("templates");
      if (!live) return;
      live.innerHTML = `<details class="questions"><summary>Start from a template — each one says what scope it produces</summary>
        <div class="chips" style="margin-top:10px">${state.templates.map((item) => `<button data-action="template"
          data-template="${esc(item.id)}" title="${esc(item.why)}">${esc(item.name)} · ${item.scope.required} areas</button>`).join("")}</div></details>`;
    } catch { /* the composer still works without templates */ }
  }

  function questionGridHtml() {
    return state.questions.slice(0, 12).map((question) => `
      <div class="q">
        <label for="q-${question.id}">${esc(question.text)}</label>
        <select id="q-${question.id}" data-q="${question.id}">
          <option value="">let the planner infer</option>
          ${question.options.map((option) => `<option value="${esc(option.value)}">${esc(option.label)}</option>`).join("")}
        </select>
      </div>`).join("");
  }

  function wireComposer() {
    const idea = document.getElementById("idea");
    if (!idea) return;
    loadTemplates();
    const carried = takeIdea();
    if (carried && !idea.value) {
      idea.value = carried;
      idea.focus();
      toast("Your idea is loaded — press Generate plan.");
    }
    idea.addEventListener("keydown", (event) => {
      if (event.key === "Enter" && (event.metaKey || event.ctrlKey)) document.getElementById("generate").click();
    });
  }

  function readComposer() {
    const idea = document.getElementById("idea")?.value.trim() || "";
    const notes = document.getElementById("notes")?.value.trim() || "";
    const answers = {};
    document.querySelectorAll("#qgrid select[data-q]").forEach((select) => {
      if (select.value) answers[select.dataset.q] = select.value;
    });
    return { idea, notes, answers };
  }

  // ── generation ─────────────────────────────────────────────
  async function generate() {
    const { idea, notes, answers } = readComposer();
    if (idea.split(/\s+/).filter(Boolean).length < 3) return toast("Describe the app in a sentence first.", true);
    const progress = document.getElementById("progress");
    const button = document.getElementById("generate");
    button.disabled = true;
    progress.innerHTML = `<div class="progress"><div class="stage"><span class="spinner"></span>
      <span id="progress-text">Reading the idea…</span></div><div class="bar"><span id="bar" style="width:8%"></span></div></div>`;
    try {
      const created = state.project?.id
        ? { project: state.project }
        : await api("/api/projects", { method: "POST", body: { idea, answers } });
      state.project = created.project;
      state.projects = (await api("/api/projects")).projects;
      const started = await api(`/api/projects/${state.project.id}?action=generate`,
        { method: "POST", body: { answers, notes, use_model: true } });
      if (started.reason) toast(started.reason, true);
      await pollJob(started.job.id);
    } catch (error) {
      button.disabled = false;
      progress.innerHTML = `<div class="banner bad">${esc(error.message)}</div>`;
    }
  }

  async function pollJob(jobId) {
    const text = () => document.getElementById("progress-text");
    const bar = () => document.getElementById("bar");
    const widths = { queued: 8, engine: 28, composing: 66, saving: 88, finished: 100 };
    for (let attempt = 0; attempt < 300; attempt += 1) {
      const { job } = await api(`/api/jobs/${jobId}`);
      if (text()) text().textContent = job.detail || job.stage;
      if (bar()) {
        const counted = (job.detail || "").match(/(\d+)\s+of\s+(\d+)/);
        bar().style.width = counted
          ? `${Math.min(94, 40 + (number(counted[1]) / Math.max(1, number(counted[2]))) * 50)}%`
          : `${widths[job.stage] || 40}%`;
      }
      if (job.status === "done") {
        await openVersion(job.version_id);
        const wanted = `#/p/${state.project.id}/v/${job.version_id}/${state.section}`;
        if (location.hash !== wanted) history.replaceState(null, "", wanted);
        return;
      }
      if (job.status === "error") {
        document.getElementById("progress").innerHTML = `<div class="banner bad">The plan failed: ${esc(job.error || "unknown error")}</div>
          <div class="actions-row"><button class="ghost small" data-action="retry-generate">Try again</button></div>`;
        const generateButton = document.getElementById("generate");
        if (generateButton) generateButton.disabled = false;
        return;
      }
      await new Promise((done) => setTimeout(done, 1200));
    }
    document.getElementById("progress").innerHTML = `<div class="banner">Still working — refresh in a minute. The job continues on the server.</div>`;
  }

  // ── project / version ──────────────────────────────────────
  async function openProject(projectId, versionId = null, section = "overview") {
    try {
      const data = await api(`/api/projects/${projectId}`);
      state.project = data.project;
      state.versions = data.versions || [];
      const target = versionId || state.versions[0]?.id;
      if (target) return openVersion(target, section);
      renderProjectShell();
    } catch (error) {
      toast(error.message, true);
      location.hash = "#/";
    }
  }

  function renderProjectShell() {
    root.innerHTML = chrome(`
      <div class="app">
        <aside class="side"><h2>Projects</h2><div id="project-list">${projectListHtml()}</div>
          <h2>New plan</h2><button class="primary" style="width:100%" data-action="new-project">Describe an app</button></aside>
        <main class="main">
          <div class="head"><div><h1>${esc(state.project.title || state.project.idea)}</h1>
            <div class="sub">${esc(state.project.idea)}</div></div></div>
          <div class="composer">${composerHtml()}</div>
        </main>
      </div>`);
    wireComposer();
  }

  async function openVersion(versionId, section = null) {
    let data;
    try {
      data = await api(`/api/versions/${versionId}`);
    } catch (error) {
      toast(error.message, true);
      if (state.project) location.hash = `#/p/${state.project.id}`;
      return;
    }
    state.data = data;
    state.version = data.version;
    state.section = section || state.section || "overview";
    if (state.project) state.versions = (await api(`/api/projects/${state.project.id}`)).versions || state.versions;
    renderVersion();
    ensureClarify(versionId);
    if (state.section === "overview") setTimeout(() => { loadDigest(); loadTeam(); planSkillsHtml(); }, 0);
  }

  function renderVersion() {
    if (!state.data) return;
    const { version, composed, meta, plan } = state.data;
    const warnings = (meta.warnings || []).filter(Boolean);
    const written = (meta.written || []).length;
    const provenance = meta.sections || {};
    const composed_by_model = meta.source === "model" || meta.source === "mixed";
    const headline = meta.source === "mixed"
      ? `Partly written: ${written} of ${Object.keys(provenance).length || 12} sections came from ${esc(meta.model || "a model")}. The rest is the framework's own wording.`
      : meta.source === "model"
        ? "Written by the model, inside the framework's plan."
        : "This is a framework draft, not AI prose.";
    const banner = (meta.degraded || meta.source === "mixed" || (composed_by_model && warnings.length))
      ? `<div class="banner">${headline}
           ${meta.reason ? esc(meta.reason) : ""} ${warnings.length ? `<details style="margin-top:6px"><summary>${warnings.length} note${warnings.length > 1 ? "s" : ""}</summary>${list(warnings)}</details>` : ""}</div>`
      : "";
    const source = meta.source === "model"
      ? `written by ${esc(meta.model)}`
      : meta.source === "mixed"
        ? `${written}/${Object.keys(provenance).length || 12} sections written by ${esc(meta.model || "the model")}`
        : "framework draft";
    root.innerHTML = chrome(`
      <div class="app">
        <aside class="side">
          <h2>Projects</h2><div id="project-list">${projectListHtml()}</div>
          <h2>New plan</h2><button class="primary" style="width:100%" data-action="new-project">Describe an app</button>
          <h2>Versions</h2>
          <div class="versions" style="flex-direction:column;align-items:stretch">
            ${state.versions.map((item) => `<button data-action="version" data-id="${item.id}" aria-current="${item.id === version.id}">v${item.number} · ${esc((item.created_at || "").slice(0, 16).replace("T", " "))}</button>`).join("")}
          </div>
          ${state.versions.length > 1 ? `<button class="ghost small" style="width:100%;margin-top:8px" data-action="diff">Compare latest two</button>` : ""}
        </aside>
        <main class="main">
          <div class="head">
            <div>
              <div class="meta-line">${esc(source)} · v${version.number} · ${esc(plan.profile.card)} · ${esc(plan.archetype.name || "unclassified")}</div>
              <h1>${esc(composed.summary?.title || plan.idea)}</h1>
              <div class="sub">${esc(composed.summary?.one_liner || plan.idea)}</div>
            </div>
            <div style="display:flex;gap:6px;flex-wrap:wrap">
              <button class="small" data-action="download-md">Markdown</button>
              <button class="small" data-action="download-json">JSON</button>
            </div>
          </div>
          ${banner}
          <div class="snav">${sectionNav(provenance)}</div>
          <div id="section-body">${sectionHtml(provenance)}</div>
        </main>
      </div>`);
  }

  const SECTION_LABELS = [["overview", "Overview"], ["use_cases", "Use cases"], ["scenarios", "Scenarios"],
    ["flows", "Flows"], ["business", "Business"], ["ux", "UI / UX"], ["logic", "Logic"], ["data", "Data"],
    ["system", "System"], ["risks", "Risks"], ["delivery", "Delivery"], ["metrics", "Metrics"],
    ["framework", "Framework map"], ["gates", "Gates & review"], ["export", "Export"]];

  function sectionNav(provenance = {}) {
    return SECTION_LABELS.map(([key, label]) => {
      // A section the model did not write is marked, quietly: the tab still opens it.
      const draft = provenance[key] === "framework" && Object.values(provenance).includes("model");
      return `<button data-action="section" data-section="${key}" aria-current="${state.section === key}"
               class="${draft ? "draft" : ""}" title="${draft ? "Written by the framework, not the model" : ""}">${label}${draft ? '<sup title="framework draft">·</sup>' : ""}</button>`;
    }).join("");
  }

  function sectionHtml(provenance = {}) {
    return sectionNote(provenance) + sectionToolbar() + renderSection();
  }

  function sectionToolbar() {
    const key = state.section;
    if (!state.data || ["overview", "framework", "gates", "export"].includes(key)) return "";
    if (!state.config?.model?.available) return "";
    const credits = state.user?.entitlements?.credits ?? 0;
    if (credits <= 0) {
      return `<div class="section-bar"><span class="meta-line">No AI credits left, so this section stays as it is · <a href="#/pricing">see plans</a></span></div>`;
    }
    const provenance = state.data.meta?.sections || {};
    const fromModel = provenance[key] === "model";
    return `<div class="section-bar">
      <button class="ghost small" data-action="rewrite" data-section="${key}">
        ${fromModel ? "Rewrite this section again" : "Write this section with the model"} · 1 credit</button>
      <span class="meta-line">${fromModel ? "It was written by the model; a rewrite makes a new version." : "The framework wrote this one. The model may say it better — or worse."}</span>
    </div>`;
  }

  function clarifyPanel() {
    const versionId = state.data?.version?.id;
    if (!versionId) return "";
    const data = state.clarify[versionId];
    if (!data || data.error) return "";
    const questions = data.questions || [];
    if (!questions.length) return "";
    return `<div class="clarify" id="clarify">
      <div class="meta-line">What this plan still needs from you · ${data.source === "model"
        ? `asked by ${esc(state.config?.model?.model || "the model")}` : "the plan's own unresolved questions"}</div>
      ${questions.map((question, index) => `
        <div class="ask">
          <label for="ask-${index}">${esc(question.question)}</label>
          ${question.answer === "choice"
            ? `<select id="ask-${index}" data-ask="${index}" data-qid="${esc(question.question_id || "")}">
                 <option value="">skip</option>
                 ${question.options.map((option) => `<option value="${esc(option.value)}">${esc(option.label)}</option>`).join("")}
               </select>`
            : `<textarea id="ask-${index}" rows="2" data-ask="${index}" placeholder="A sentence is enough"></textarea>`}
          ${question.why ? `<div class="meta-line">${esc(question.why)}${question.areas?.length ? ` · ${esc(question.areas.join(", "))}` : ""}</div>` : ""}
        </div>`).join("")}
      <div class="actions-row">
        <button class="secondary small" data-action="whatif">See what changes (free)</button>
        <button class="primary small" data-action="replan">Re-plan with my answers</button>
      </div>
      <p class="hint">The comparison runs the same engine on those answers — no model, no credit.
        Re-planning writes a new version and uses one.</p>
      <div id="variant-out"></div>
      <div id="progress"></div>
    </div>`;
  }

  async function ensureClarify(versionId) {
    if (!versionId || state.clarify[versionId]) return;
    state.clarify[versionId] = null;
    try {
      const data = await api(`/api/versions/${versionId}/clarify`, { method: "POST", body: {} });
      state.clarify[versionId] = data.clarifications;
    } catch (error) {
      state.clarify[versionId] = { error: error.message, questions: [] };
    }
    // Redraw only if the reader is still on the overview of this version.
    if (state.section === "overview" && state.data?.version?.id === versionId) {
      const body = document.getElementById("section-body");
      if (body) body.innerHTML = sectionHtml(state.data.meta?.sections || {});
    }
  }

  function sectionNote(provenance = {}) {
    if (state.section === "framework" || state.section === "gates" || state.section === "export") return "";
    if (provenance[state.section] !== "framework") return "";
    if (!Object.values(provenance).includes("model")) return "";
    return `<p class="form-note" style="margin:0 0 12px">The model did not write this section — this is the framework's own wording, from the areas, evidence and gates in the plan.</p>`;
  }

  // ── section renderers ──────────────────────────────────────
  function renderSection() {
    const { composed, plan } = state.data;
    switch (state.section) {
      case "overview": return renderOverview(plan, composed);
      case "use_cases": return renderUseCases(composed.use_cases);
      case "scenarios": return renderScenarios(composed.scenarios);
      case "flows": return renderFlows(composed.flows);
      case "business": return renderBusiness(composed.business);
      case "ux": return renderUx(composed.ux);
      case "logic": return renderLogic(composed.logic);
      case "data": return renderData(composed.data);
      case "system": return renderSystem(composed.system);
      case "risks": return renderRisks(composed.risks);
      case "delivery": return renderDelivery(composed.delivery);
      case "metrics": return renderMetrics(composed.metrics);
      case "framework": return renderFramework(plan);
      case "gates": return renderGates(plan);
      case "export": return renderExport();
      default: return renderOverview(plan, composed);
    }
  }

  function renderOverview(plan, composed) {
    return clarifyPanel() + overviewBody(plan, composed);
  }

  function overviewBody(plan, composed) {
    const tier = (axis, label) => `<div class="card"><div class="meta-line">${label}</div>
      <div class="v">${esc(plan.profile[axis].tier)}</div>
      <div class="w">${esc(plan.profile[axis].reasons.join("; "))}</div></div>`;
    return `<div class="section">
      <div class="tier">${tier("complexity", "Complexity")}${tier("assurance", "Assurance")}${tier("purpose", "Purpose depth")}</div>
      <h2 style="margin-top:26px">The plan in one page</h2>
      ${composed.summary?.problem ? `<p><strong>The problem.</strong> ${esc(composed.summary.problem)}</p>` : ""}
      ${composed.summary?.solution ? `<p><strong>The product.</strong> ${esc(composed.summary.solution)}</p>` : ""}
      ${composed.summary?.audience ? `<p><strong>Who it is for.</strong> ${esc(composed.summary.audience)}</p>` : ""}
      ${composed.summary?.success_metric ? `<p><strong>Success looks like.</strong> ${esc(composed.summary.success_metric)}</p>` : ""}
      <div class="split" style="margin-top:18px">
        <div><h3>What could kill it</h3>${list(composed.summary?.risks)}</div>
        <div><h3>Deliberately out of scope</h3>${list(composed.summary?.out_of_scope)}</div>
      </div>
      <h3>How the framework read the idea</h3>
      <dl class="kv">
        <dt>Archetype</dt><dd>${esc(plan.archetype.name || "unclassified")} — ${esc(plan.archetype.family || "")} <span class="muted">(${esc(plan.archetype.confidence.level)})</span></dd>
        <dt>Classic failure</dt><dd>${esc(plan.archetype.classic_failure || "unknown")}</dd>
        <dt>Scope</dt><dd>${plan.counts.required} areas required · ${plan.counts.conditional} conditional · ${plan.counts.deferred} deferred</dd>
        <dt>Roles</dt><dd>${plan.counts.roles} implied${plan.coverage.gaps.length ? ` · nobody yet accountable for ${esc(plan.coverage.gaps.join(", "))}` : ""}</dd>
        <dt>Open questions</dt><dd>${plan.unknowns.length} unanswered</dd>
      </dl>
      <div id="digest"></div>
      <div id="plan-skills"></div>
      <div class="section" style="padding-left:0;padding-right:0">
        <h3>Ask this plan</h3>
        <p class="meta-line">Answers are quotations from the plan with their source, not a model's summary:
          if the plan does not say, the answer says so.</p>
        <div class="actions-row">
          <input type="text" id="ask-question" placeholder="What evidence closes privacy?" style="max-width:420px">
          <button class="ghost small" data-action="ask">Ask</button>
        </div>
        <div id="ask-answer"></div>
      </div>
      <div id="team"></div>
      <h3>Next moves</h3>
      ${plan.actions.slice(0, 5).map((action) => `<p><strong>${esc(action.area)} ${esc(action.title)}</strong> — ${esc(action.action)} <span class="meta-line">${esc(action.gate)}</span></p>`).join("")}
    </div>`;
  }

  function renderUseCases(cases = []) {
    if (!cases.length) return `<div class="banner">No use cases were returned. Regenerate, or write them against P1 and P2.</div>`;
    return `<div class="section"><h2>Use cases</h2>
      <p>Who does what, and what has to be true before and after. The failure branch is part of the case.</p>
      ${cases.map((item) => `<div class="card" style="margin-bottom:14px">
        <h3 style="margin-top:0">${esc(item.name)} ${tags(item.areas)}</h3>
        <p><strong>Actor.</strong> ${esc(item.actor || "—")} &nbsp; <strong>Goal.</strong> ${esc(item.goal || "—")}</p>
        ${item.preconditions?.length ? `<div class="split"><div><h4>Before</h4>${list(item.preconditions)}</div><div><h4>After</h4>${list(item.postconditions)}</div></div>` : ""}
        ${item.steps?.length ? `<h4>Steps</h4>${list(item.steps, true)}` : ""}
        ${item.alternatives?.length ? `<h4>If it goes wrong</h4>${list(item.alternatives)}` : ""}
      </div>`).join("")}</div>`;
  }

  function renderScenarios(items = []) {
    if (!items.length) return `<div class="banner">No scenarios were returned.</div>`;
    return `<div class="section"><h2>Scenarios</h2>
      <p>Concrete paths through the product, including the ones that go wrong or get abused.</p>
      <div class="scroll"><table><thead><tr><th>Scenario</th><th>Kind</th><th>What happens</th><th>Expected</th><th>Areas</th></tr></thead><tbody>
      ${items.map((item) => `<tr><td><strong>${esc(item.name)}</strong></td><td>${esc(item.kind)}</td>
        <td>${esc(item.narrative)}</td><td>${esc(item.expected)}</td><td>${tags(item.areas)}</td></tr>`).join("")}
      </tbody></table></div></div>`;
  }

  function renderFlows(items = []) {
    if (!items.length) return `<div class="banner">No flows were returned.</div>`;
    return `<div class="section"><h2>Flows</h2>
      ${items.map((flow) => `<div class="card" style="margin-bottom:16px">
        <h3 style="margin-top:0">${esc(flow.name)} ${tags(flow.areas)}</h3>
        <p class="meta-line">Trigger: ${esc(flow.trigger || "—")}</p>
        ${flow.steps?.length ? `<table><thead><tr><th>#</th><th>Step</th><th>System</th><th>State</th></tr></thead><tbody>
          ${flow.steps.map((step, index) => `<tr><td>${index + 1}</td><td>${esc(step.step)}</td><td>${esc(step.system)}</td><td>${esc(step.state)}</td></tr>`).join("")}
        </tbody></table>` : ""}
        ${flow.states?.length ? `<p><strong>States.</strong> ${flow.states.map((s) => `<code>${esc(s)}</code>`).join(" ")}</p>` : ""}
        ${flow.errors?.length ? `<h4>Failure paths</h4>${list(flow.errors)}` : ""}
      </div>`).join("")}</div>`;
  }

  function renderBusiness(business = {}) {
    return `<div class="section"><h2>Business</h2>
      ${business.model ? `<p><strong>Model.</strong> ${esc(business.model)}</p>` : ""}
      ${business.pricing_metric ? `<p><strong>Pricing metric.</strong> ${esc(business.pricing_metric)}</p>` : ""}
      ${business.packaging?.length ? `<h3>Packaging</h3>${list(business.packaging)}` : ""}
      ${business.unit_economics?.length ? `<h3>Unit economics</h3>
        <p class="hint">Figures are assumptions to verify, never facts the planner claims to know.</p>
        <div class="scroll"><table><thead><tr><th>Line</th><th>Assumption</th><th>How to verify</th></tr></thead><tbody>
        ${business.unit_economics.map((row) => `<tr><td>${esc(row.line)}</td><td>${esc(row.assumption)}</td><td>${esc(row.how_to_verify)}</td></tr>`).join("")}
        </tbody></table></div>` : ""}
      ${business.gtm?.length ? `<h3>Go to market</h3>${list(business.gtm)}` : ""}
      ${business.competition_questions?.length ? `<h3>Questions about competitors</h3>
        <p class="hint">The planner has no competitor data and does not invent any. These are the questions you must answer.</p>
        ${list(business.competition_questions)}` : ""}
      ${tags(business.areas)}
    </div>`;
  }

  function renderUx(ux = {}) {
    return `<div class="section"><h2>UI and UX</h2>
      ${ux.navigation ? `<p><strong>Navigation.</strong> ${esc(ux.navigation)}</p>` : ""}
      ${ux.screens?.length ? `<table><thead><tr><th>Screen</th><th>Purpose</th><th>States</th><th>Areas</th></tr></thead><tbody>
        ${ux.screens.map((screen) => `<tr><td><strong>${esc(screen.name)}</strong></td><td>${esc(screen.purpose)}</td>
          <td>${(screen.states || []).map((state) => `<code>${esc(state)}</code>`).join(" ") || "—"}</td><td>${tags(screen.areas)}</td></tr>`).join("")}
      </tbody></table>` : ""}
      <div class="split">
        <div>${ux.principles?.length ? `<h3>Principles</h3>${list(ux.principles)}` : ""}</div>
        <div>${ux.accessibility?.length ? `<h3>Accessibility</h3>${list(ux.accessibility)}` : ""}</div>
      </div></div>`;
  }

  function renderLogic(logic = {}) {
    return `<div class="section"><h2>Rules and logic</h2>
      ${logic.rules?.length ? `<table><thead><tr><th>Rule</th><th>Why</th><th>When it fails, the user sees</th><th>Areas</th></tr></thead><tbody>
        ${logic.rules.map((rule) => `<tr><td>${esc(rule.rule)}</td><td>${esc(rule.why)}</td><td>${esc(rule.error)}</td><td>${tags(rule.areas)}</td></tr>`).join("")}
      </tbody></table>` : ""}
      ${logic.permissions?.length ? `<h3>Permissions</h3><table><thead><tr><th>Role</th><th>Can</th><th>Cannot</th></tr></thead><tbody>
        ${logic.permissions.map((row) => `<tr><td>${esc(row.role)}</td><td>${esc((row.can || []).join(", "))}</td><td>${esc((row.cannot || []).join(", "))}</td></tr>`).join("")}
      </tbody></table>` : ""}
      ${logic.state_machines?.length ? `<h3>State machines</h3>${list(logic.state_machines)}` : ""}
      ${logic.edge_cases?.length ? `<h3>Edge cases</h3>${list(logic.edge_cases)}` : ""}
    </div>`;
  }

  function renderData(data = {}) {
    return `<div class="section"><h2>Data</h2>
      <p>Personal data is a design decision, not a column type. Retention and deletion are part of the model.</p>
      ${data.entities?.length ? `<table><thead><tr><th>Entity</th><th>Fields</th><th>Personal data</th><th>Retention</th></tr></thead><tbody>
        ${data.entities.map((entity) => `<tr><td><strong>${esc(entity.name)}</strong></td><td>${esc((entity.fields || []).join(", "))}</td>
          <td><span class="pill ${entity.pii === "none" ? "" : "warn"}">${esc(entity.pii)}</span></td><td>${esc(entity.retention)}</td></tr>`).join("")}
      </tbody></table>` : ""}
      ${data.lifecycle?.length ? `<h3>Lifecycle</h3>${list(data.lifecycle)}` : ""}
      ${data.deletion ? `<p><strong>Deletion.</strong> ${esc(data.deletion)}</p>` : ""}
      ${tags(data.areas)}</div>`;
  }

  function renderSystem(system = {}) {
    return `<div class="section"><h2>System</h2>
      ${system.architecture?.length ? `<h3>Architecture</h3>${list(system.architecture)}` : ""}
      ${system.services?.length ? `<h3>Services</h3>${list(system.services)}` : ""}
      ${system.integrations?.length ? `<h3>Integrations</h3>${list(system.integrations)}` : ""}
      ${system.nfr?.length ? `<h3>Non-functional targets</h3>
        <p class="hint">Targets to confirm, not measurements. Each needs a way to be measured.</p>
        <table><thead><tr><th>Metric</th><th>Target</th><th>Why</th></tr></thead><tbody>
        ${system.nfr.map((row) => `<tr><td>${esc(row.metric)}</td><td>${esc(row.target)}</td><td>${esc(row.why)}</td></tr>`).join("")}
        </tbody></table>` : ""}
      ${tags(system.areas)}</div>`;
  }

  function renderRisks(risks = []) {
    if (!risks.length) return `<div class="banner">No risks were returned.</div>`;
    return `<div class="section"><h2>Risks</h2>
      <p>Each one needs a trigger, a mitigation and a role that owns it — otherwise it is a worry.</p>
      <table><thead><tr><th>Risk</th><th>Trigger</th><th>Mitigation</th><th>Owner</th><th>Areas</th></tr></thead><tbody>
      ${risks.map((risk) => `<tr><td><strong>${esc(risk.risk)}</strong></td><td>${esc(risk.trigger)}</td>
        <td>${esc(risk.mitigation)}</td><td>${esc(risk.owner_role)}</td><td>${tags(risk.areas)}</td></tr>`).join("")}
      </tbody></table></div>`;
  }

  function renderDelivery(delivery = {}) {
    return `<div class="section"><h2>Delivery</h2>
      <p>Milestones are gates, not dates: each closes when its exit criteria exist.</p>
      ${delivery.milestones?.length ? `<table><thead><tr><th>Milestone</th><th>Gate</th><th>Exit criteria</th><th>Long lead</th></tr></thead><tbody>
        ${delivery.milestones.map((item) => `<tr><td><strong>${esc(item.name)}</strong></td><td>${esc(item.gate)}</td>
          <td>${esc((item.exit_criteria || []).join("; "))}</td><td>${item.long_lead ? '<span class="pill warn">yes</span>' : "no"}</td></tr>`).join("")}
      </tbody></table>` : ""}
      ${delivery.critical_path?.length ? `<h3>Critical path</h3>${list(delivery.critical_path)}` : ""}
      ${delivery.team?.length ? `<h3>Team implied by the scope</h3>${list(delivery.team)}` : ""}
    </div>`;
  }

  function renderMetrics(metrics = {}) {
    return `<div class="section"><h2>Metrics</h2>
      ${metrics.north_star ? `<p><strong>North star.</strong> ${esc(metrics.north_star)}</p>` : ""}
      ${metrics.guardrails?.length ? `<h3>Guardrails</h3>${list(metrics.guardrails)}` : ""}
      ${metrics.events?.length ? `<h3>Events to instrument</h3>${list(metrics.events)}` : ""}
    </div>`;
  }

  function renderFramework(plan) {
    const areas = state.data.areas || {};
    const byLayer = {};
    plan.required.forEach((id) => {
      const area = areas[id];
      if (!area) return;
      (byLayer[area.layer] = byLayer[area.layer] || []).push(id);
    });
    const layers = Object.keys(byLayer).sort((a, b) => a - b).map((layer) => `
      <h3>Layer ${layer} — ${esc(areas[byLayer[layer][0]].layerName)}</h3>
      <table><thead><tr><th>Area</th><th>What it must do</th><th>Evidence that closes it</th><th>Accountable</th></tr></thead><tbody>
      ${byLayer[layer].map((id) => `<tr><td><code>${esc(id)}</code> ${esc(areas[id].title)}</td>
        <td>${esc(areas[id].requirement)}</td><td>${esc(areas[id].evidence)}</td><td>${esc(areas[id].roleLabel)}</td></tr>`).join("")}
      </tbody></table>`).join("");
    return `<div class="section"><h2>The framework map</h2>
      <p>${plan.counts.required} of 72 areas apply. This is the deterministic half of the plan: it is what the
        prose above has to answer, and it is the same every time for the same idea and answers.</p>${layers}</div>`;
  }

  function renderGates(plan) {
    const gates = plan.gates.map((gate) => `<div class="card" style="margin-bottom:12px">
      <h3 style="margin-top:0">${esc(gate.id)} · ${esc(gate.title)}</h3>
      <p class="meta-line">${esc(gate.question)}</p>
      <table><thead><tr><th>Required</th><th>Evidence</th><th>Your areas</th><th>Where you stand</th></tr></thead><tbody>
      ${gate.rows.map((row) => `<tr><td>${esc(row.required)}</td><td>${esc(row.evidence)}</td>
        <td>${esc((row.applies_to || []).join(", ") || "—")}</td><td>${esc(row.status || "")}</td></tr>`).join("")}
      </tbody></table></div>`).join("");
    return `<div class="section"><h2>Gates and review</h2>
      <p>Evidence, not dates. Paste an evidence register to see which gates actually open.</p>
      ${gates}
      <h3>Review this plan</h3>
      <div class="split">
        <div><button class="small" data-action="register-template">Load an empty register</button></div>
        <div><button class="primary small" data-action="run-review">Review against this register</button></div>
      </div>
      <textarea id="register" rows="10" style="margin-top:10px;font-family:var(--mono);font-size:12px" placeholder='{"items": {"G0/Problem": {"state": "E", "artefact": "…", "url": "…", "date": "2026-12-01", "owner": "PM"}}, "gates": {"G3": {"reviewer": "…"}}, "waivers": []}'></textarea>
      <div id="review-output"></div></div>`;
  }

  function renderExport() {
    return `<div class="section"><h2>Export</h2>
      <p>The Markdown document contains the composed plan and the framework appendix — the whole thing, in one file.</p>
      <div class="actions-row">
        <button class="primary" data-action="download-md">Download Markdown</button>
        <button data-action="download-json">Download JSON</button>
        <button data-action="print">Print / save as PDF</button>
      </div>
      <h3 style="margin-top:26px">Take it to where the work happens</h3>
      <p>One issue per area, with what the framework requires, the evidence that closes it, the gate it
        blocks and the role accountable for it. Import into Linear, Jira or GitHub Issues.</p>
      <div class="actions-row">
        <button data-action="issues" data-format="csv">Issues · CSV</button>
        <button data-action="issues" data-format="md">Issues · Markdown</button>
        <button data-action="issues" data-format="json">Issues · JSON</button>
        <label class="meta-line" style="display:flex;align-items:center;gap:6px">
          <input type="checkbox" id="with-unknowns"> include the unanswered questions</label>
      </div>
      <p class="meta-line">In CI: <code>python3 -m planner gate plan.json --register register.json --require G3</code>
        exits non-zero until that gate has evidence.</p>
      <h3 style="margin-top:26px">Send it to someone who has to say yes</h3>
      <p>A read-only link opens in any browser — no account, nothing editable — and anyone you send it
        to can record a decision against this exact version, with their name and a date.</p>
      <div class="actions-row">
        <button data-action="create-share">Create a review link</button>
        <span class="meta-line">Approval is a record that someone read it, not a legal signature.</span>
      </div>
      <div id="shares"></div>
      <div id="activity"></div>
      <h3 style="margin-top:26px">Compliance starter pack</h3>
      <p>Four documents a team has to complete — DPIA, data map, WCAG 2.2 AA and ASVS — pre-filled from
        what this plan obliges, with every gap marked TODO and the role that must sign it. Not legal
        advice, and the pack says so on every page.</p>
      <div id="compliance"></div>
      <div id="stack"></div>
      <div class="banner info" style="margin-top:16px">Payments are handled on the web only. If you are reading this inside
        an installed app, manage your plan at the web address — nothing is charged from the app.</div></div>`;
  }

  function digestHtml(data) {
    const summary = data.summary || {};
    if (!summary.evidence_recorded) {
      return `<div class="delta"><strong>Is this plan still true?</strong>
        <div class="meta-line">No evidence register is saved for this version, so nothing here can be
          checked yet. Every gate reports blocked until someone records what is true — the review tab
          has the template.</div></div>`;
    }
    const next = (data.next || []).slice(0, 3).map((item) =>
      `<div><strong>${esc(item.gate)} · ${esc(item.item)}</strong>
        <span class="meta-line">${esc(item.owner || "no owner")}${item.date ? ` · ${esc(item.date)}` : ""} — ${esc(item.why)}</span></div>`).join("");
    const changes = data.changes && !data.changes.identical
      ? `<div class="meta-line">Since the previous version: ${data.changes.entering.length} areas in,
          ${data.changes.leaving.length} out, ${data.changes.deferred.length} deferred,
          ${data.changes.unknowns_resolved} questions closed.</div>` : "";
    return `<div class="delta">
      <div><strong>Is this plan still true?</strong>
        <span class="meta-line">${summary.gates_open} gates open · ${summary.gates_blocked} not ·
          ${summary.open_items} items open · ${summary.stale_items} evidence older than 180 days</span></div>
      ${summary.first_gate_not_open ? `<div class="meta-line">First gate not open: ${esc(summary.first_gate_not_open)}</div>` : ""}
      ${next || `<div class="meta-line">Nothing urgent: every item has an owner and a date.</div>`}
      ${changes}
      ${summary.signoffs ? `<div class="meta-line">${summary.approvals} approval(s), ${summary.changes_requested} asking for changes.</div>` : ""}
      <div><button class="ghost small" data-action="digest-md">Download the digest</button></div>
    </div>`;
  }

  async function loadTeam() {
    if (!state.version || !document.getElementById("team")) return;
    const owner = (state.data?.access || "owner") === "owner";
    try {
      const [comments, members] = await Promise.all([
        api(`/api/versions/${state.version.id}/comments`),
        state.project ? api(`/api/projects/${state.project.id}/members`).catch(() => ({ members: [] })) : { members: [] },
      ]);
      const live = document.getElementById("team");
      if (!live) return;
      const author = (item) => esc(item.author);
      live.innerHTML = `<h3>Team and discussion</h3>
        <p class="meta-line">${state.data?.access === "owner" ? "Where the plan is shared with people who have to live with it." : "You were invited to this project. You can read it and comment; the owner does the changing."}</p>
        ${owner ? `<div class="actions-row" style="margin:8px 0 4px">
            <input type="email" id="invite-email" placeholder="teammate@company.com" style="max-width:260px">
            <button class="ghost small" data-action="invite">Invite to comment</button></div>` : ""}
        ${members.length ? `<p class="meta-line">On this project: ${members.map((m) => `${esc(m.email)} (${esc(m.role)})`).join(" · ")}</p>` : ""}
        <div id="comment-list">${comments.comments.length
          ? comments.comments.map((item) => `<div class="comment"><div class="meta-line">${author(item)}${item.area ? ` · ${esc(item.area)}` : ""} · ${esc((item.created_at || "").slice(0, 16).replace("T", " "))}</div>
              <div>${esc(item.body)}</div></div>`).join("")
          : `<p class="meta-line">No comments yet. Leave one about an area — the id (e.g. R2) is enough.</p>`}</div>
        <div class="actions-row" style="margin-top:8px">
          <input type="text" id="comment-area" placeholder="Area (optional)" style="max-width:120px">
          <input type="text" id="comment-body" placeholder="What is wrong with this part of the plan?" style="max-width:420px">
          <button class="ghost small" data-action="comment">Comment</button>
        </div>`;
    } catch (error) {
      const live = document.getElementById("team");
      if (live) live.innerHTML = `<p class="meta-line">${esc(error.message)}</p>`;
    }
  }

  async function loadActivity() {
    if (!document.getElementById("activity")) return;
    try {
      const data = await api("/api/activity?limit=12");
      const live = document.getElementById("activity");
      if (!live) return;
      live.innerHTML = `<h3 style="margin-top:26px">Activity</h3>
        <p class="meta-line">What happened on this account, newest first: generations, links, signatures,
          reviews and comments.</p>
        <table class="stack-table"><tbody>${(data.events || []).map((event) => `<tr>
          <td class="meta-line" style="white-space:nowrap">${esc((event.created_at || "").slice(0, 16).replace("T", " "))}</td>
          <td><strong>${esc(event.kind)}</strong></td><td class="meta-line">${esc(event.detail || "")}</td></tr>`).join("")}
        </tbody></table>`;
    } catch (error) {
      const live = document.getElementById("activity");
      if (live) live.innerHTML = `<p class="meta-line">${esc(error.message)}</p>`;
    }
  }

  async function loadDigest() {
    if (!state.version || !document.getElementById("digest")) return;
    // The node is replaced whenever the page re-renders, so look it up again after the fetch rather
    // than writing into a node the user can no longer see.
    try {
      const data = await api(`/api/versions/${state.version.id}/digest`);
      const live = document.getElementById("digest");
      if (live) live.innerHTML = digestHtml(data.digest);
    } catch (error) {
      const live = document.getElementById("digest");
      if (live) live.innerHTML = `<p class="meta-line">${esc(error.message)}</p>`;
    }
  }

  function variantHtml(delta) {
    if (!delta) return "";
    if (delta.identical) {
      return `<div class="delta"><strong>Nothing moves.</strong> Those answers do not change which areas
        apply — the plan already assumes them.</div>`;
    }
    const counts = delta.counts_delta || {};
    const line = (items, label) => items.length
      ? `<div><strong>${label}</strong> ${items.slice(0, 12).map((item) =>
          `<span class="area-chip" title="${esc(item.title)}">${esc(item.area)}</span>`).join(" ")}
          ${items.length > 12 ? `<span class="meta-line">+${items.length - 12} more</span>` : ""}</div>` : "";
    return `<div class="delta">
      <div><strong>${esc(delta.name)}</strong> · ${delta.counts.required} required (${counts.required >= 0 ? "+" : ""}${counts.required}),
        ${delta.counts.conditional} conditional (${counts.conditional >= 0 ? "+" : ""}${counts.conditional}),
        ${delta.counts.deferred} deferred (${counts.deferred >= 0 ? "+" : ""}${counts.deferred})</div>
      ${line(delta.entering, "Enters scope:")}
      ${line(delta.leaving, "Leaves scope:")}
      ${delta.deferred.length ? `<div><strong>Defers:</strong> ${delta.deferred.map((item) => esc(item.area)).join(" ")}</div>` : ""}
      ${delta.unknowns_resolved.length ? `<div class="meta-line">Answers ${delta.unknowns_resolved.length} question(s), including “${esc(delta.unknowns_resolved[0])}”.</div>` : ""}
      ${delta.profile_changes && Object.keys(delta.profile_changes).length
        ? `<div class="meta-line">Tiers: ${Object.entries(delta.profile_changes).map(([axis, pair]) => `${esc(axis)} ${esc(pair[0])} → ${esc(pair[1])}`).join(" · ")}</div>` : ""}
      <div class="meta-line">Re-planning would produce exactly this, and a version you can diff.</div>
    </div>`;
  }

  async function loadCompliance() {
    const box = document.getElementById("compliance");
    if (!box || !state.version) return;
    try {
      const data = await api(`/api/versions/${state.version.id}/compliance`);
      state.compliance = data;
      const live = document.getElementById("compliance");
      if (!live) return;
      live.innerHTML = `<table class="stack-table"><thead><tr><th>Document</th><th>Who signs it</th>
        <th>Gaps</th><th></th></tr></thead><tbody>${data.documents.map((doc) => `<tr>
          <td><strong>${esc(doc.title)}</strong></td><td class="meta-line">${esc(doc.owner)}</td>
          <td class="meta-line">${doc.markdown.split("\n").filter((line) => /TODO|not checked|not verified/.test(line)).length} rows</td>
          <td><button class="ghost small" data-action="compliance-doc" data-doc="${esc(doc.id)}">Download</button></td>
        </tr>`).join("")}</tbody></table>
        <p class="meta-line">${esc(data.caveat || "")}</p>`;
    } catch (error) {
      const live = document.getElementById("compliance");
      if (live) live.innerHTML = `<p class="meta-line">${esc(error.message)}</p>`;
    }
  }

  async function loadShares() {
    const box = document.getElementById("shares");
    if (!box || !state.version) return;
    try {
      const data = await api(`/api/versions/${state.version.id}/share`);
      const shares = (data.shares || []).filter((item) => !item.revoked);
      if (!shares.length) { box.innerHTML = ""; return; }
      const stateLabel = { open: "open", closed: "closed", expired: "expired", revoked: "revoked" };
      box.innerHTML = `<table class="stack-table"><thead><tr><th>Link</th><th>Opened</th>
        <th>Decisions</th><th></th></tr></thead><tbody>${shares.map((item) => `<tr>
          <td>${item.state === "open"
              ? `<a href="${esc(item.url)}" target="_blank" rel="noopener noreferrer">${esc(item.label || "review link")}</a>`
              : `<span>${esc(item.label || "review link")}</span>`}
            <div class="meta-line">${esc(item.created_at.slice(0, 10))} · ${esc(stateLabel[item.state] || item.state)}
              · ${item.expires_at ? `stops ${esc(item.expires_at.slice(0, 10))}` : "no expiry"}
              ${item.signoff ? " · sign-off on" : " · read only"}</div></td>
          <td class="meta-line">${item.opens} time${item.opens === 1 ? "" : "s"}</td>
          <td class="meta-line">${item.signoffs.length
            ? item.signoffs.map((who) => `${esc(who.name)} ${who.decision === "approve" ? "approved" : "wants changes"}${who.email ? ` <span class="meta-line">${esc(who.email)}</span>` : ""}`).join("<br>")
            : "none yet"}</td>
          <td>${item.state === "open"
              ? `<button class="ghost small" data-action="close-share" data-token="${esc(item.token)}">Close</button>
                 <button class="ghost small" data-action="revoke-share" data-token="${esc(item.token)}">Revoke</button>`
              : ""}</td>
          </tr>`).join("")}</tbody></table>
        <p class="meta-line">Closing stops the link and keeps what was signed against it. Revoking deletes
          the link and its decisions.</p>`;
    } catch (error) { box.innerHTML = `<p class="meta-line">${esc(error.message)}</p>`; }
  }

  async function loadStack() {
    const box = document.getElementById("stack");
    if (!box || !state.version) return;
    box.innerHTML = `<h3 style="margin-top:26px">Roles, and what to build with</h3>
      <p class="meta-line">Reading the catalogue…</p>`;
    try {
      const data = await api(`/api/versions/${state.version.id}/stack?limit=2`);
      const roles = data.stack.roles || [];
      box.innerHTML = `<h3 style="margin-top:26px">Roles, and what to build with</h3>
        <p>The catalogue's resources for the role that owns each area. A listing is not an endorsement:
          nothing was run, and the licence is the one the repository declared.</p>
        <table class="stack-table"><thead><tr><th>Role</th><th>Areas</th><th>Catalogue</th></tr></thead><tbody>
        ${roles.map((role) => `<tr><td><strong>${esc(role.role)}</strong><div class="meta-line">${esc(role.pack || "")}</div></td>
          <td class="meta-line">${role.areas.length} area${role.areas.length === 1 ? "" : "s"}</td>
          <td>${role.repositories.map((repo) => `<div><a href="${esc(repo.url)}" target="_blank" rel="noopener noreferrer">${esc(repo.name)}</a>
            <span class="meta-line"> · ${esc(repo.licence || "licence unknown")} · ${esc(repo.maintenance || "?")}</span></div>`).join("") || `<span class="meta-line">nothing in the catalogue</span>`}</td></tr>`).join("")}
        </tbody></table>
        <p class="meta-line">${esc(data.stack.note || "")}</p>`;
    } catch (error) {
      box.innerHTML = `<p class="meta-line">${esc(error.message)}</p>`;
    }
  }

  // ── area detail ────────────────────────────────────────────
  function showArea(areaId) {
    const area = state.data?.areas?.[areaId];
    if (!area) return;
    const backdrop = document.createElement("div");
    backdrop.className = "modal-backdrop";
    backdrop.innerHTML = `<div class="modal">
      <div class="meta-line">${esc(areaId)} · layer ${area.layer} · ${esc(area.roleLabel)}</div>
      <h2 style="margin:6px 0 10px;font-size:22px">${esc(area.title)}</h2>
      <p><strong>Must.</strong> ${esc(area.requirement)}</p>
      <p><strong>Evidence.</strong> ${esc(area.evidence)}</p>
      <p><strong>Acceptance.</strong> ${esc(area.acceptance)}</p>
      <p><strong>If skipped.</strong> ${esc(area.risks)}</p>
      <p class="meta-line">Options: ${esc(area.options)}</p>
      <button data-action="close-modal">Close</button>
    </div>`;
    backdrop.addEventListener("click", (event) => {
      if (event.target === backdrop || event.target.dataset.action === "close-modal") backdrop.remove();
    });
    document.body.appendChild(backdrop);
  }

  // ── pricing ────────────────────────────────────────────────
  function renderPricingCards(container) {
    const plans = state.config?.plans || [];
    const billing = state.config?.billing || {};
    if (!container) return;
    container.innerHTML = plans.map((plan) => `
      <div class="price-card ${plan.id === "pro" ? "feature" : ""}">
        <div class="meta-line">${esc(plan.name)}</div>
        <div class="amount">${esc(plan.price)}${plan.interval ? `<span style="font-size:14px;color:var(--ink-faint)"> / ${esc(plan.interval)}</span>` : ""}</div>
        <ul>${plan.features.map((feature) => `<li>${esc(feature)}</li>`).join("")}</ul>
        ${plan.id === "pro"
          ? `<button class="primary" data-action="upgrade" style="width:100%">${esc(plan.cta)}</button>
             ${installed() ? `<p class="form-note">You are in the installed app: subscriptions are bought on the web.</p>` : ""}`
          : `<a href="${state.user ? "#/" : "#/signup"}" style="display:block;text-align:center;padding:9px;border:1px solid var(--line);border-radius:9px;text-decoration:none">${esc(plan.cta)}</a>`}
      </div>`).join("") + `
      <p class="form-note" style="grid-column:1/-1">Payments mode on this deployment: <strong>${esc(billing.mode || "unknown")}</strong>.
      ${billing.mode === "live" ? "Stripe Checkout; card details never touch this server." :
        billing.mode === "test" ? "Test mode — upgrades here do not charge anything." :
        "No payment provider is configured, so nothing can be bought on this deployment."}</p>`;
  }

  function viewPricing() {
    root.innerHTML = chrome(`<div class="landing"><div class="eyebrow">Pricing</div>
      <h1 style="font-family:var(--serif);font-size:clamp(28px,4vw,40px);margin:0 0 18px">Pay once a month, on the web.</h1>
      <div class="pricing" id="pricing"></div>
      <div class="footer-note">Subscriptions are sold on the web only — never inside the installed app, and never
        through a store. Card details go straight to Stripe; this server stores a customer id and a status.</div></div>`);
    renderPricingCards(document.getElementById("pricing"));
  }

  async function upgrade() {
    if (installed()) return toast("Subscriptions are bought on the web. Open this page in a browser.", true);
    try {
      const data = await api("/api/billing/checkout", { method: "POST", body: {} });
      if (data.url) location.href = data.url;
      else toast("The payment provider did not return a checkout link.", true);
    } catch (error) {
      const canTest = state.config?.billing?.dev_upgrade;
      if (canTest) {
        if (!confirm("This deployment has no payment provider configured. Upgrade this account in test mode?")) return;
        try {
          const data = await api("/api/billing/dev-upgrade", { method: "POST", body: {} });
          state.user = data.user;
          toast("Test upgrade applied — nothing was charged.");
          route();
          return;
        } catch (inner) {
          return toast(inner.message, true);
        }
      }
      toast(error.message, true);
    }
  }

  // ── actions ────────────────────────────────────────────────
  const actions = {
    "auth-mode": (node) => { state.authMode = node.dataset.mode; viewAuth(); },
    logout: async () => {
      await api("/api/auth/logout", { method: "POST", body: {} }).catch(() => {});
      state.user = null; state.projects = []; state.project = null; state.data = null;
      location.hash = "#/";
      route();
    },
    pricing: () => { location.hash = "#/pricing"; },
    upgrade,
    "new-project": () => {
      state.project = null;
      location.hash = "#/";
      viewWorkspace();
      const main = document.getElementById("main");
      if (main) main.innerHTML = emptyComposer();
      wireComposer();
    },
    example: (node) => {
      const idea = document.getElementById("idea");
      if (idea) { idea.value = node.dataset.idea; idea.focus(); }
    },
    generate,
    open: (node) => { location.hash = `#/p/${node.dataset.id}`; },
    version: (node) => { location.hash = `#/p/${state.project.id}/v/${node.dataset.id}/${state.section}`; },
    "landing-plan": () => {
      const idea = (document.getElementById("landing-idea")?.value || "").trim();
      if (idea.split(/\s+/).filter(Boolean).length < 3) return toast("Describe the app in a sentence first.", true);
      keepIdea(idea);
      if (state.user) {
        location.hash = "#/";
        route();
        const box = document.getElementById("idea");
        if (box) { box.value = takeIdea(); box.focus(); box.scrollIntoView({ block: "center" }); }
        return;
      }
      location.hash = "#/signup";
    },
    rewrite: async (node) => {
      const key = node.dataset.section;
      const id = state.data?.version?.id;
      if (!key || !id) return;
      if (!confirm("Rewrite this section with the model? It writes a new version of the plan and uses one AI credit.")) return;
      node.disabled = true;
      try {
        const data = await api(`/api/versions/${id}/sections/${key}`, { method: "POST", body: {} });
        toast(`v${data.version.number} — ${key.replace(/_/g, " ")} rewritten by ${data.model}.`);
        state.clarify = {};
        state.user = (await api("/api/me")).user;
        await openProject(state.project.id, data.version.id, key);
        const wanted = `#/p/${state.project.id}/v/${data.version.id}/${key}`;
        if (location.hash !== wanted) history.replaceState(null, "", wanted);
      } catch (error) {
        node.disabled = false;
        toast(error.message, true);
      }
    },
    replan: async (node) => {
      const answers = {};
      const notes = [];
      document.querySelectorAll("#section-body .ask").forEach((ask) => {
        const field = ask.querySelector("[data-ask]");
        const value = (field?.value || "").trim();
        if (!value) return;
        if (field.tagName === "SELECT" && field.dataset.qid) answers[field.dataset.qid] = value;
        else notes.push(`${ask.querySelector("label")?.textContent || "Question"}: ${value}`);
      });
      if (!Object.keys(answers).length && !notes.length) return toast("Answer at least one question first.", true);
      node.disabled = true;
      document.getElementById("progress").innerHTML = `<div class="progress"><div class="stage"><span class="spinner"></span>
        <span id="progress-text">Reading your answers…</span></div><div class="bar"><span id="bar" style="width:8%"></span></div></div>`;
      try {
        const started = await api(`/api/projects/${state.project.id}?action=generate`,
          { method: "POST", body: { answers, notes: notes.join("\n") } });
        if (started.reason) toast(started.reason, true);
        state.clarify = {};
        await pollJob(started.job.id);
        state.user = (await api("/api/me")).user;
      } catch (error) {
        node.disabled = false;
        toast(error.message, true);
      }
    },
    section: (node) => {
      state.section = node.dataset.section;
      if (state.section === "export") setTimeout(() => { loadStack(); loadShares(); loadCompliance(); loadActivity(); }, 0);
      if (state.section === "overview") setTimeout(() => { loadDigest(); loadTeam(); planSkillsHtml(); }, 0);
      document.querySelectorAll(".snav button").forEach((button) =>
        button.setAttribute("aria-current", String(button.dataset.section === state.section)));
      document.getElementById("section-body").innerHTML = sectionHtml(state.data?.meta?.sections || {});
    },
    area: (node) => showArea(node.dataset.area),
    "download-md": async () => {
      try {
        const data = await api(`/api/versions/${state.version.id}/markdown`);
        download(`${slug(state.data.composed.summary?.title)}-plan.md`, data.markdown);
      } catch (error) { toast(error.message, true); }
    },
    "download-json": () => {
      download(`${slug(state.data.composed.summary?.title)}-plan.json`,
        JSON.stringify({ version: state.data.version, plan: state.data.plan, composed: state.data.composed, meta: state.data.meta }, null, 2),
        "application/json");
    },
    print: () => window.print(),
    "create-share": async (node) => {
      if (node.disabled) return;
      node.disabled = true;
      try {
        const data = await api(`/api/versions/${state.version.id}/share`,
          { method: "POST", body: { label: "client review", signoff: true } });
        await loadShares();
        const url = `${location.origin}${data.share.url}`;
        try { await navigator.clipboard.writeText(url); toast("Link copied to the clipboard."); }
        catch { window.prompt("Copy this link:", url); }
      } catch (error) { toast(error.message, true); }
      finally { node.disabled = false; }
    },
    "export-account": async () => {
      try {
        const response = await fetch("/api/account/export", { credentials: "same-origin" });
        if (!response.ok) throw new Error((await response.json()).error || "the export failed");
        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.download = "planner-account.json";
        document.body.appendChild(link);
        link.click();
        link.remove();
        URL.revokeObjectURL(url);
        toast("Downloaded. That file is the whole account.");
      } catch (error) { toast(error.message, true); }
    },
    "retry-generate": () => generate(),
    "change-email": async () => {
      const email = (document.getElementById("account-new-email")?.value || "").trim();
      const password = document.getElementById("account-email-password")?.value || "";
      if (!email) return toast("Type the new address first.", true);
      if (!password) return toast("The password is the proof it is you.", true);
      try {
        const data = await api("/api/account/email", { method: "POST", body: { email, password } });
        if (data.changed) {
          state.user = { ...state.user, email: data.email, email_verified: false };
          toast(data.verification_sent
            ? `Address changed to ${data.email}. Confirm it from the mail we sent.`
            : `Address changed to ${data.email}. The confirmation mail could not be sent.`);
          return viewAccount();
        }
        toast("That is already the address on the account.");
      } catch (error) {
        toast(error.message, true);
      }
    },
    "change-password": async () => {
      const current_password = document.getElementById("account-current-password")?.value || "";
      const password = document.getElementById("account-new-password")?.value || "";
      if (!current_password || !password) return toast("Both passwords are needed.", true);
      try {
        const data = await api("/api/account/password", { method: "POST", body: { current_password, password } });
        state.user = data.user;
        toast("Password changed. Every other session was signed out.");
        viewAccount();
      } catch (error) {
        toast(error.message, true);
      }
    },
    "revoke-session": async (node) => {
      const id = node?.dataset?.id || "";
      if (!id) return;
      if (!window.confirm("Sign this device out? It will need the password to come back.")) return;
      try {
        const data = await api(`/api/account/sessions/${id}`, { method: "DELETE" });
        if (data.current) {
          state.user = null;
          toast("Signed out on this device.");
          location.hash = "#/";
          return render();
        }
        toast("That device is signed out.");
        viewAccount();
      } catch (error) { toast(error.message, true); }
    },
    "revoke-others": async () => {
      if (!window.confirm("Sign out every other device? This one stays signed in.")) return;
      try {
        const data = await api("/api/account/sessions/revoke-others", { method: "POST", body: {} });
        toast(data.revoked ? `${data.revoked} other session${data.revoked === 1 ? "" : "s"} ended.`
                           : "There were no other sessions.");
        viewAccount();
      } catch (error) { toast(error.message, true); }
    },
    "forgot": async () => {
      const field = document.getElementById("email");
      const email = (field?.value || prompt("The email on the account:") || "").trim();
      if (!email) return;
      try {
        await api("/api/auth/forgot", { method: "POST", body: { email } });
        toast("If that account exists, a reset link is on its way. It works once, for 30 minutes.");
      } catch (error) {
        toast(error.message, true);
      }
    },
    "resend-verification": async () => {
      try {
        const data = await api("/api/auth/verify/resend", { method: "POST", body: {} });
        toast(data.already_verified ? "That address is already confirmed."
          : "Sent. The link works for seven days.");
      } catch (error) {
        toast(error.message, true);
      }
    },
    "delete-account": async (node) => {
      const password = document.getElementById("account-password")?.value || "";
      const confirm = (document.getElementById("account-confirm")?.value || "").trim().toLowerCase();
      if (confirm !== "delete") return toast("Type delete in the confirmation box.", true);
      if (!password) return toast("Your password is required.", true);
      node.disabled = true;
      try {
        await api("/api/account", { method: "DELETE", body: { password } });
        state.user = null;
        toast("Account deleted.");
        location.hash = "#/";
        route();
      } catch (error) { toast(error.message, true); node.disabled = false; }
    },
    "close-share": async (node) => {
      try {
        await api(`/api/shares/${node.dataset.token}/close`, { method: "POST" });
        await loadShares();
        toast("Link closed; the signatures stay on the record.");
      } catch (error) { toast(error.message, true); }
    },
    "revoke-share": async (node) => {
      try {
        await api(`/api/shares/${node.dataset.token}`, { method: "DELETE" });
        await loadShares();
        toast("Link closed.");
      } catch (error) { toast(error.message, true); }
    },
    issues: async (node) => {
      const format = node.dataset.format || "csv";
      const unknowns = document.getElementById("with-unknowns")?.checked ? "&unknowns=1" : "";
      try {
        const data = await api(`/api/versions/${state.version.id}/issues?format=${format}${unknowns}`);
        download(data.filename, data.content,
          format === "json" ? "application/json" : format === "csv" ? "text/csv" : "text/markdown");
        toast(`${data.count} issues exported.`);
      } catch (error) { toast(error.message, true); }
    },
    "compliance-doc": async (node) => {
      const docs = state.compliance?.documents || [];
      const doc = docs.find((item) => item.id === node.dataset.doc);
      if (!doc) return;
      const slug = (state.data?.plan?.idea || "plan").toLowerCase().replace(/[^a-z0-9]+/g, "-").slice(0, 40);
      download(`${slug}-${doc.filename}`, doc.markdown, "text/markdown");
    },
    comment: async () => {
      const body = document.getElementById("comment-body")?.value?.trim();
      const area = document.getElementById("comment-area")?.value?.trim() || "";
      if (!body) return;
      try {
        await api(`/api/versions/${state.version.id}/comments`, { method: "POST", body: { body, area } });
        document.getElementById("comment-body").value = "";
        await loadTeam();
      } catch (error) { toast(error.message, true); }
    },
    invite: async () => {
      const email = document.getElementById("invite-email")?.value?.trim();
      if (!email) return;
      try {
        const data = await api(`/api/projects/${state.project.id}/members`,
          { method: "POST", body: { email, role: "commenter" } });
        const mode = data.invite?.mode;
        toast(mode === "smtp"
          ? `Invitation emailed to ${email}. They sign up with that address.`
          : mode === "outbox"
            ? `Invitation saved for ${email}. No mail server is configured, so nothing was sent.`
            : `Invitation saved, but the mail to ${email} could not be sent.`);
        await loadTeam();
      } catch (error) { toast(error.message, true); }
    },
    "skill-path": async (node) => {
      const background = document.getElementById("skill-background")?.value;
      const goal = document.getElementById("skill-goal")?.value;
      const hours = Number(document.getElementById("skill-hours")?.value || 6);
      const language = document.getElementById("skill-language")?.value || null;
      const out = document.getElementById("skill-path");
      node.disabled = true;
      out.innerHTML = `<p class="meta-line">Choosing, in order, with the hours you have…</p>`;
      try {
        const data = await api("/api/skills/plan", { method: "POST", body: { background, goal, hours, language } });
        state.skillPath = data.path;
        out.innerHTML = skillPathHtml(data.path, state.skillAtlas);
      } catch (error) {
        out.innerHTML = `<div class="banner bad">${esc(error.message)}</div>`;
      } finally { node.disabled = false; }
    },
    "skill-download": () => {
      const path = state.skillPath;
      if (!path) return;
      const lines = [`# A path to ${path.goal} work, from a ${path.background} start`, "",
        `${path.weeks} weeks at ${path.hours_per_week} hours a week. Atlas verified ${path.verified_on}.`, ""];
      path.phases.forEach((phase) => {
        lines.push(`## ${phase.name} — ${phase.weeks} week(s)`, "");
        phase.skills.forEach((skill) => {
          lines.push(`### ${skill.name} (${skill.hours}h)`, skill.why);
          skill.repositories.forEach((repo) => lines.push(`- [${repo.repo}](${repo.url}) — ${repo.licence}`));
          lines.push("");
        });
        lines.push(`**Do this:** ${phase.project}`, "");
      });
      download("ai-skill-path.md", lines.join("\n"), "text/markdown");
    },
    template: (node) => {
      const template = (state.templates || []).find((item) => item.id === node.dataset.template);
      if (!template) return;
      document.getElementById("idea").value = template.idea;
      Object.entries(template.answers || {}).forEach(([key, value]) => {
        const field = document.querySelector(`#q-${key}`);
        if (field) field.value = value;
      });
      toast(`${template.name}: ${template.scope.required} areas in scope (${template.profile}).`);
    },
    ask: async () => {
      const question = document.getElementById("ask-question")?.value?.trim();
      const out = document.getElementById("ask-answer");
      if (!question || !out) return;
      out.innerHTML = `<p class="meta-line">Reading the plan…</p>`;
      try {
        const data = await api(`/api/versions/${state.version.id}/ask`, { method: "POST", body: { question } });
        out.innerHTML = data.grounded
          ? `<div class="delta"><div>${esc(data.answer)}</div>
               ${data.passages.map((item) => `<div class="meta-line"><strong>${esc(item.source)}</strong> — ${esc(item.kind)}</div>`).join("")}
               <div class="meta-line">${esc(data.note)}</div></div>`
          : `<div class="banner">${esc(data.note)}</div>`;
      } catch (error) {
        out.innerHTML = `<div class="banner bad">${esc(error.message)}</div>`;
      }
    },
    "digest-md": async () => {
      try {
        const data = await api(`/api/versions/${state.version.id}/digest`);
        download(`plan-digest-v${state.version.number}.md`, data.markdown, "text/markdown");
      } catch (error) { toast(error.message, true); }
    },
    whatif: async () => {
      const answers = {};
      document.querySelectorAll("#section-body .ask").forEach((ask) => {
        const field = ask.querySelector("[data-ask]");
        if (field?.tagName === "SELECT" && field.value && field.dataset.qid) answers[field.dataset.qid] = field.value;
      });
      const out = document.getElementById("variant-out");
      if (!Object.keys(answers).length) {
        out.innerHTML = `<p class="meta-line">Pick at least one framework answer above; free-text answers
          are read by the model, not by the engine, so they cannot be compared for free.</p>`;
        return;
      }
      out.innerHTML = `<p class="meta-line">Computing…</p>`;
      try {
        const data = await api(`/api/versions/${state.version.id}/variants`,
          { method: "POST", body: { variants: [{ name: "with your answers", answers }] } });
        out.innerHTML = variantHtml(data.variants[0]);
      } catch (error) { out.innerHTML = `<div class="banner bad">${esc(error.message)}</div>`; }
    },
    "register-template": async () => {
      try {
        const data = await api(`/api/versions/${state.version.id}/review?template=1`);
        document.getElementById("register").value = JSON.stringify(data.register, null, 2);
        toast("Empty register loaded — fill in what is true.");
      } catch (error) { toast(error.message, true); }
    },
    "run-review": async () => {
      const raw = document.getElementById("register").value.trim();
      let register = {};
      if (raw) {
        try { register = JSON.parse(raw); } catch { return toast("That register is not valid JSON.", true); }
      }
      try {
        const data = await api(`/api/versions/${state.version.id}/review`, { method: "POST", body: { register } });
        const summary = data.review.summary;
        document.getElementById("review-output").innerHTML = `<div class="banner" style="margin-top:12px">
          ${summary.pass} open · ${summary.conditions} with conditions · ${summary.blocked} blocked · ${summary.failed} failed —
          first gate not open: <strong>${esc(summary.first_gate_not_open || "none")}</strong></div>
          <div class="scroll"><table><thead><tr><th>Gate</th><th>Verdict</th><th>What is missing</th></tr></thead><tbody>
          ${data.review.gates.map((gate) => `<tr><td>${esc(gate.id)} · ${esc(gate.title)}</td>
            <td class="verdict ${esc(gate.verdict.replace(/ /g, "-"))}">${esc(gate.verdict)}</td>
            <td>${esc((gate.reasons || []).slice(0, 2).join("; ") || "—")}</td></tr>`).join("")}
          </tbody></table></div>`;
      } catch (error) { toast(error.message, true); }
    },
    diff: async () => {
      const [newer, older] = state.versions;
      if (!older) return toast("Two versions are needed.", true);
      try {
        const data = await api(`/api/projects/${state.project.id}/diff?a=${older.id}&b=${newer.id}`);
        download(`diff-v${older.number}-to-v${newer.number}.md`, data.markdown);
      } catch (error) { toast(error.message, true); }
    },
  };

  document.addEventListener("click", (event) => {
    const node = event.target.closest("[data-action]");
    if (!node) return;
    const handler = actions[node.dataset.action];
    if (!handler) return;
    event.preventDefault();
    handler(node, event);
  });

  // Installability is a shell cache; the plans themselves stay on the server.
  if ("serviceWorker" in navigator) {
    window.addEventListener("load", () => {
      navigator.serviceWorker.register("/sw.js").catch(() => {});
    });
  }

  // A return from a mail link or from Stripe is a moment the user is waiting for an answer.
  // Say what happened, refresh the session, and take the parameter out of the address bar.
  async function handleReturnParams() {
    let params;
    try { params = new URLSearchParams(location.search); } catch { return; }
    const verified = params.get("verified");
    const billing = params.get("billing");
    if (!verified && !billing) return;
    if (verified === "1") toast("Email confirmed. Password resets can reach you now.");
    if (verified === "0") toast("That confirmation link is invalid or has expired.", true);
    if (billing === "success") toast("Payment received. Pro can take a moment to appear while Stripe confirms it.");
    if (billing === "cancelled") toast("Checkout cancelled; nothing was charged.");
    params.delete("verified");
    params.delete("billing");
    const clean = location.pathname + (params.toString() ? `?${params}` : "") + location.hash;
    try { history.replaceState(null, "", clean); } catch { /* a WebView without history still works */ }
    try {
      const me = await api("/api/me");
      state.user = me.user;
    } catch { /* not signed in: the landing page is the right answer */ }
  }

  // ── boot ───────────────────────────────────────────────────
  async function bootstrap() {
    const [config, questions] = await Promise.all([
      api("/api/config").catch(() => null),
      api("/api/questions").catch(() => ({ questions: [] })),
    ]);
    state.config = config;
    state.questions = questions.questions || [];
    try {
      const me = await api("/api/me");
      state.user = me.user;
      state.projects = (await api("/api/projects")).projects;
    } catch {
      state.user = null;
    }
  }

  window.addEventListener("hashchange", route);
  bootstrap().then(handleReturnParams).then(route).catch((error) => {
    root.innerHTML = `<div class="landing"><h1>Something broke loading the app</h1><p>${esc(error.message)}</p></div>`;
  });
})();
