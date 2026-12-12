# Accounts and cross-device sync — what exists, what does not, and why

Someone will ask "does it sync?". The honest answer is: **the data moves, the accounts do not
exist.** This page is the whole story so the answer is a link rather than a shrug.

## What exists today

| Need | Path | Proof |
|---|---|---|
| Take your work to a new phone or browser | **More → Export plan**, then **More → Import plan** on the other device | `app/tests/ui.test.mjs` — "an exported profile brings the plan back", "it brings the saved rows and the compare list back", "it brings the language back" |
| Send someone the shortlist you found | The search lives in the address bar (`#/search?q=…&licence=permissive`) and ⧉ Copy link puts it on the clipboard | "a pasted search link restores the words", "copy link puts the current view on the clipboard" |
| Keep your own record | The exported JSON is plain, dated and readable: `{exported, catalogue, plan, favourites, compare, auditSel, lang}` | the export in `app/app.js` |
| Nothing leaves the device | There is no network call at runtime; `docs/PRIVACY.md` states it | the CSP, and `docs/USER-STORIES.md` |

The exported file is the unit of sync. It carries plan statuses, saved rows, the compare list, the
audit selection and the interface language, and import is all-or-nothing: a file without a plan is
refused rather than half-applied.

## What does not exist, deliberately

- **No accounts.** Nothing to sign up for, nothing to leak, no password to reset. The app works on a
  train with no signal, which is the case it was built for.
- **No server-side sync.** Sync needs somewhere to put the data, which means a database, an auth
  system, a conflict story for two devices editing the same plan, and a privacy policy that covers
  what is now on someone else's disk. Every one of those is a project, and none of them is needed to
  answer "which repository should I open?".
- **No browser-cloud sync.** `localStorage` is per-origin per-browser. A static host cannot merge two
  devices' plans without exactly the backend above.

## What real sync would take, if it is ever wanted

Written down so the decision is not relitigated from scratch:

1. **A backend** (Supabase is in the repository's connected apps) with one table per device-blind
   record: `profile(id, user_id, payload jsonb, updated_at)`, RLS so a row is readable only by its
   owner.
2. **Identity**: magic-link email or an OAuth provider. This is the point where "no accounts" ends,
   so it should be opt-in and the app must keep working — and keep everything — signed out.
3. **A merge rule**: last-writer-wins per *area* key, not per profile, so two devices ticking
   different plan areas do not erase each other. The plan is a sparse map, which makes this cheap:
   `{areaId: 'done'|'skip'}` merged field by field, `favourites` as a union, `compare` truncated to
   four by the newer list.
4. **A conflict surface**: one toast and a "Kept the newer A7 from this device" line under More. The
   app already refuses to swallow a failed write (`storageBroken`), so the failure case has a home.
5. **Tests**: export/import parity (the JSON is already the wire format), a merge test per rule, and
   an offline test that queues changes and replays them.

Until then: export, move, import. It takes ten seconds and it cannot be breached.
