/* AdSense, only where there is something to read, and only after a person says yes.
 *
 * The slot is hidden HTML from the build. This file decides three things, in order:
 *   1. is this a content page? /repo/, /area/, /role/ and /pack/ are; search, saved, legal and the
 *      404 are not.
 *   2. has the reader consented? Nothing is requested from Google before they do.
 *   3. then load the loader once, reveal the unit and push it.
 *
 * Clicking "Ad settings" in the footer forgets the choice and asks again. Rejecting is a real
 * rejection: no script, no request, no cookie.
 */
(() => {
  const slot = document.getElementById("ad-slot");
  if (!slot) return;

  // AdSense is a web product. The same bundle ships inside the Android shell, where ads are AdMob's
  // programme and AdSense is not permitted: remove the unit and make no request.
  const inApp = Boolean(window.Capacitor) || /\bwv\b|; wv\)/.test(navigator.userAgent || "");
  if (inApp) {
    slot.remove();
    return;
  }

  const contentPage = /^\/(repo|area|role|pack)\//.test(location.pathname || "/");
  if (!contentPage) {
    slot.remove();
    return;
  }

  const unit = slot.querySelector(".adsbygoogle");
  const client = unit ? unit.getAttribute("data-ad-client") : "";
  if (!unit || !client) return;

  const KEY = "ai-skills-ads";
  let choice = null;
  try { choice = localStorage.getItem(KEY); } catch { choice = null; }

  const remember = (value) => {
    try { localStorage.setItem(KEY, value); } catch { /* private mode: ask again next time */ }
  };

  const load = () => {
    if (window.__aiSkillsAdsLoaded) return;
    if (navigator.onLine === false) return;  // offline: the catalogue still works, the ad waits
    window.__aiSkillsAdsLoaded = true;
    const loader = document.createElement("script");
    loader.async = true;
    loader.crossOrigin = "anonymous";
    loader.src = "https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=" + encodeURIComponent(client);
    loader.onload = () => {
      slot.hidden = false;
      (window.adsbygoogle = window.adsbygoogle || []).push({});
    };
    loader.onerror = () => { slot.hidden = true; };
    document.head.appendChild(loader);
  };

  const banner = () => {
    if (document.getElementById("ad-consent")) return;
    const box = document.createElement("div");
    box.id = "ad-consent";
    box.className = "ad-consent";
    box.setAttribute("role", "region");
    box.setAttribute("aria-label", "Advertising consent");
    box.innerHTML = `
      <p><strong>May this page show ads?</strong> The catalogue itself has no tracking. Ads, if you
      allow them, are served by Google, which may use cookies. <a href="/privacy/">What is collected</a>
      · <a href="https://policies.google.com/technologies/partner-sites" rel="noopener">How Google uses data</a>.</p>
      <div class="ad-consent-actions">
        <button type="button" class="btn" data-ad-allow>Allow ads</button>
        <button type="button" class="btn ghost" data-ad-deny>No ads</button>
      </div>`;
    box.querySelector("[data-ad-allow]").addEventListener("click", () => {
      remember("yes");
      box.remove();
      load();
    });
    box.querySelector("[data-ad-deny]").addEventListener("click", () => {
      remember("no");
      box.remove();
    });
    document.body.appendChild(box);
  };

  if (choice === "yes") {
    load();
  } else if (choice === null) {
    banner();
  }

  document.querySelectorAll("[data-ad-settings]").forEach((link) => {
    link.addEventListener("click", (event) => {
      event.preventDefault();
      try { localStorage.removeItem(KEY); } catch { /* nothing stored anyway */ }
      window.__aiSkillsAdsLoaded = false;
      slot.hidden = true;
      banner();
    });
  });
})();
