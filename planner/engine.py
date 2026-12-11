"""The app planner: idea in, plan out.

The engine is deterministic and offline. Given a one-line idea it proposes an archetype and a
profile, asks only the questions the idea did not answer, then applies the trigger rules from
`app-planning/ASSESSMENT.md` to decide which of the 72 areas apply — and why, in a sentence each.

It is deliberately not clever about things it cannot know: every inference is labelled, every
unanswered question becomes an unknown with a way to resolve it, and market facts are never
invented.
"""
from __future__ import annotations

import os
import re
import sys
from typing import Dict, List, Optional, Sequence, Set

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from planner import extract  # noqa: E402

TIER_ORDER = {
    "C": ["C0", "C1", "C2", "C3", "C4", "C5"],
    "A": ["A0", "A1", "A2", "A3", "A4"],
    "P": ["P1", "P2", "P3", "P4", "P5", "P6", "P7"],
}

# A few everyday words that the atlas names do not contain. Editorial, and kept small: a wrong
# mapping is worse than a missing one, because it makes the planner confidently wrong.
SYNONYMS = {
    # consumer
    "chat": "Messaging and chat", "messenger": "Messaging and chat", "dm": "Messaging and chat",
    "social": "Social feed network", "feed": "Social feed network", "followers": "Social feed network",
    "video": "Short-video and creator platform", "photo": "Short-video and creator platform",
    "music": "Music and podcast streaming", "podcast": "Music and podcast streaming",
    "game": "Casual or mobile game", "games": "Casual or mobile game", "gaming": "Casual or mobile game",
    "fitness": "Wellness and fitness tracker", "workout": "Wellness and fitness tracker",
    "gym": "Wellness and fitness tracker", "exercise": "Wellness and fitness tracker",
    "calorie": "Wellness and fitness tracker", "diet": "Wellness and fitness tracker",
    "meditation": "Mental health and meditation", "mood": "Mental health and meditation",
    "news": "News and publishing", "blog": "News and publishing", "newsletter": "News and publishing",
    "forum": "Community, forum and Q&A", "community": "Community, forum and Q&A", "qa": "Community, forum and Q&A",
    "reviews": "Local discovery and reviews", "discovery": "Local discovery and reviews",
    "calculator": "Personal utility", "notes": "Personal utility", "utility": "Personal utility",
    # commerce and money
    "ecommerce": "D2C e-commerce", "shop": "D2C e-commerce", "store": "D2C e-commerce",
    "checkout": "D2C e-commerce", "cart": "D2C e-commerce",
    "marketplace": "Two-sided marketplace", "sellers": "Two-sided marketplace", "buyers": "Two-sided marketplace",
    "gig": "Two-sided marketplace", "two-sided": "Two-sided marketplace",
    "delivery": "On-demand delivery and logistics", "logistics": "On-demand delivery and logistics",
    "courier": "On-demand delivery and logistics", "dispatch": "On-demand delivery and logistics",
    "booking": "Travel booking", "hotel": "Travel booking", "flight": "Travel booking", "travel": "Travel booking",
    "event": "Events and ticketing", "ticket": "Events and ticketing", "ticketing": "Events and ticketing",
    "payment": "Payments and PSP", "payments": "Payments and PSP", "psp": "Payments and PSP",
    "wallet": "Wallet and P2P transfer", "transfer": "Wallet and P2P transfer", "p2p": "Wallet and P2P transfer",
    "lending": "Lending, credit and BNPL", "loan": "Lending, credit and BNPL", "loans": "Lending, credit and BNPL",
    "credit": "Lending, credit and BNPL", "bnpl": "Lending, credit and BNPL",
    "investing": "Investing and brokerage", "stocks": "Investing and brokerage", "brokerage": "Investing and brokerage",
    "bank": "Neobank and core banking", "neobank": "Neobank and core banking", "banking": "Neobank and core banking",
    "insurance": "Insurance and claims", "claims": "Insurance and claims", "underwriting": "Insurance and claims",
    "crypto": "Crypto wallet and exchange", "defi": "DeFi protocol and smart contracts",
    "blockchain": "Blockchain node or protocol",
    # work
    "crm": "CRM and sales engagement", "leads": "CRM and sales engagement", "sales": "CRM and sales engagement",
    "project": "Project and task management", "tasks": "Project and task management", "kanban": "Project and task management",
    "docs": "Docs and knowledge base", "wiki": "Docs and knowledge base", "knowledge": "Docs and knowledge base",
    "collab": "Real-time collaboration", "collaboration": "Real-time collaboration", "whiteboard": "Real-time collaboration",
    "calendar": "Email, calendar and scheduling", "email": "Email, calendar and scheduling",
    "scheduling": "Email, calendar and scheduling", "appointments": "Email, calendar and scheduling",
    "hr": "HR, payroll and recruiting", "payroll": "HR, payroll and recruiting", "ats": "HR, payroll and recruiting",
    "recruiting": "HR, payroll and recruiting", "hiring": "HR, payroll and recruiting",
    "helpdesk": "Helpdesk and ITSM", "support": "Helpdesk and ITSM", "itsm": "Helpdesk and ITSM",
    "tickets": "Helpdesk and ITSM",
    "design": "Design and creative tools", "figma": "Design and creative tools", "creative": "Design and creative tools",
    "analytics": "Analytics and BI", "bi": "Analytics and BI", "dashboard": "Analytics and BI",
    "reporting": "Analytics and BI",
    "etl": "Data platform, ETL and warehouse", "warehouse": "Data platform, ETL and warehouse",
    "pipeline": "Data platform, ETL and warehouse",
    "admin": "Internal admin and back-office", "backoffice": "Internal admin and back-office",
    "internal": "Internal admin and back-office",
    "field": "Field service and scheduling", "technician": "Field service and scheduling",
    "document": "Document management and e-signature", "esign": "Document management and e-signature",
    "signature": "Document management and e-signature",
    "erp": "ERP and supply chain", "supply": "ERP and supply chain", "inventory": "ERP and supply chain",
    "lms": "LMS and e-learning", "course": "LMS and e-learning", "learning": "LMS and e-learning",
    "students": "LMS and e-learning", "school": "LMS and e-learning",
    "exam": "Assessment and proctoring", "proctoring": "Assessment and proctoring",
    "assessment": "Assessment and proctoring",
    # verticals
    "ehr": "Clinical records (EHR)", "emr": "Clinical records (EHR)", "clinical": "Clinical records (EHR)",
    "patient": "Clinical records (EHR)",
    "telehealth": "Telehealth and prescribing", "prescription": "Telehealth and prescribing",
    "clinic": "Telehealth and prescribing",
    "samd": "Medical device software (SaMD)", "medical": "Medical device software (SaMD)",
    "diagnostics": "Diagnostics and imaging AI", "imaging": "Diagnostics and imaging AI",
    "radiology": "Diagnostics and imaging AI",
    "property": "Real estate and property management", "rent": "Real estate and property management",
    "realestate": "Real estate and property management",
    "legal": "Legal case management and e-discovery", "case": "Legal case management and e-discovery",
    "government": "Government and civic services", "civic": "Government and civic services",
    "public": "Government and civic services",
    "identity": "Identity and verification (eID)", "kyc": "Identity and verification (eID)",
    "verification": "Identity and verification (eID)",
    "farm": "Agritech and farm management", "farming": "Agritech and farm management",
    "agri": "Agritech and farm management", "crop": "Agritech and farm management",
    "manufacturing": "Manufacturing MES and industrial", "factory": "Manufacturing MES and industrial",
    "mes": "Manufacturing MES and industrial",
    "energy": "Energy, grid and utilities", "grid": "Energy, grid and utilities",
    "utilities": "Energy, grid and utilities",
    "construction": "Construction and BIM", "bim": "Construction and BIM",
    "restaurant": "Hospitality and restaurant POS", "pos": "Hospitality and restaurant POS",
    "hospitality": "Hospitality and restaurant POS",
    "nonprofit": "Nonprofit and membership", "membership": "Nonprofit and membership",
    # infrastructure
    "saas": "Multitenant SaaS platform", "multitenant": "Multitenant SaaS platform",
    "tenant": "Multitenant SaaS platform",
    "api": "API and developer platform", "sdk": "API and developer platform",
    "developer": "API and developer platform",
    "notification": "Notification infrastructure", "push": "Notification infrastructure",
    "sms": "Notification infrastructure",
    "search": "Search and indexing", "indexing": "Search and indexing",
    "database": "Database and storage service", "storage": "Database and storage service",
    "observability": "Observability platform", "monitoring": "Observability platform",
    "metrics": "Observability platform", "alerting": "Observability platform",
    "siem": "Security product", "scanner": "Security product", "security": "Security product",
    "ai": "AI model and agent platform", "llm": "AI model and agent platform",
    "agent": "AI model and agent platform", "chatbot": "AI model and agent platform",
    "rag": "AI model and agent platform",
    "cdn": "CDN and media infrastructure", "streaming": "CDN and media infrastructure",
    "iot": "IoT platform and device management", "devices": "IoT platform and device management",
    "blockchainnode": "Blockchain node or protocol",
    "billing": "Subscription billing platform", "subscription": "Subscription billing platform",
    "nocode": "Low-code and no-code platform", "lowcode": "Low-code and no-code platform",
    "firmware": "Firmware (non-safety)",
    "robotics": "Robotics and autonomy", "autonomy": "Robotics and autonomy",
    "automotive": "Automotive and in-vehicle", "vehicle": "Automotive and in-vehicle",
    "ar": "AR, VR and spatial", "vr": "AR, VR and spatial", "spatial": "AR, VR and spatial",
    "voice": "Voice assistant and skills", "alexa": "Voice assistant and skills",
    "wearable": "Wearable companion", "watch": "Wearable companion",
    "kiosk": "Kiosk and digital signage", "signage": "Kiosk and digital signage",
    "extension": "Browser extension", "chrome": "Browser extension", "browser": "Browser extension",
    "cli": "CLI and developer utility", "devtool": "CLI and developer utility",
    "landing": "Static site and marketing page", "static": "Static site and marketing page",
    "marketing": "Static site and marketing page", "portfolio": "Static site and marketing page",
}

FAMILY_BY_NATURE = {
    "consumer": "Family 1", "marketplace": "Family 2", "b2b": "Family 3",
    "internal": "Family 3", "platform": "Family 5", "infrastructure": "Family 5",
}

STOPWORDS = {
    "a", "an", "the", "for", "to", "of", "in", "on", "and", "or", "with", "that", "this", "it",
    "is", "are", "be", "we", "i", "my", "our", "their", "they", "them", "app", "application",
    "build", "building", "make", "making", "want", "wanna", "idea", "platform", "tool", "system",
    "which", "where", "who", "how", "can", "could", "should", "would", "let", "lets", "allow",
    "allows", "help", "helps", "people", "users", "user", "use", "using", "new",
}


def words(text: str) -> List[str]:
    out = []
    for word in re.split(r"[^a-z0-9+#]+", (text or "").lower()):
        if not word or word in STOPWORDS:
            continue
        if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]
        out.append(word)
    return out


class Planner:
    """Everything the engine needs, loaded once."""

    def __init__(self, data: Optional[dict] = None):
        self.data = data or extract.bundle()
        self.areas = {area["id"]: area for area in self.data["areas"]}
        self.questions = self.data["questions"]
        self.rules = self.data["rules"]
        self.archetypes = self.data["archetypes"]
        self.gates = self.data["gates"]
        self._by_name = {a["name"]: a for a in self.archetypes}

    # ------------------------------------------------------------------ classify
    def classify(self, idea: str, limit: int = 3, nature: Optional[str] = None) -> List[dict]:
        terms = set(words(idea))
        if not terms:
            return []
        family_prior = FAMILY_BY_NATURE.get(nature or "", "")
        results = []
        for archetype in self.archetypes:
            name_terms = set(words(archetype["name"]))
            definition = set(words(archetype["definition"]))
            family = set(words(archetype["family"]))
            matched = terms & (name_terms | definition | family)
            score = 4 * len(terms & name_terms) + 2 * len(terms & definition) + len(terms & family)
            # A curated synonym pointing at this archetype is strong evidence, not a guess.
            for term in terms:
                target = SYNONYMS.get(term)
                if target and target.lower() in archetype["name"].lower():
                    score += 6
                    matched.add(term)
            if not score:
                continue
            if family_prior and archetype["family"].startswith(family_prior):
                score += 3
            # The shape the idea declared ("marketplace") beats a domain word that happens to
            # appear in the sentence ("restaurant").
            if nature and nature.replace("_", " ") in archetype["name"].lower():
                score += 3
            results.append({"archetype": archetype, "score": score, "matched": sorted(matched)})
        results.sort(key=lambda r: (-r["score"], r["archetype"]["name"]))
        return results[:limit]

    # ------------------------------------------------------------------ infer
    def infer(self, idea: str) -> Dict[str, dict]:
        """Answer questions from the idea text, recording the evidence for each inference."""
        lowered = (idea or "").lower()
        inferred = {}
        for question in self.questions:
            for hint in question.get("infer", []):
                hit = next((m for m in hint["match"] if m in lowered), None)
                if hit:
                    inferred[question["id"]] = {"value": hint["value"], "evidence": hit}
                    break
        return inferred

    # ------------------------------------------------------------------ plan
    def plan(self, idea: str, answers: Optional[Dict[str, str]] = None,
             limit_actions: int = 12) -> dict:
        answers = dict(answers or {})
        self._check_answers(answers)
        inferred = self.infer(idea)
        resolved = {}
        for question in self.questions:
            qid = question["id"]
            if answers.get(qid):
                resolved[qid] = answers[qid]
            elif qid in inferred:
                resolved[qid] = inferred[qid]["value"]

        nature = answers.get("nature") or inferred.get("nature", {}).get("value")
        candidates = self.classify(idea, nature=nature)
        archetype = candidates[0]["archetype"] if candidates else None
        confidence = self._confidence(candidates)

        profile = self._profile(archetype, resolved)
        applicability, conditional, deferred_why, tailored = self._applicability(resolved)

        required = sorted((a for a, state in applicability.items() if state == "required"),
                          key=self._area_sort)
        deferred = sorted((a for a, state in applicability.items() if state == "deferred"), key=self._area_sort)

        light_set = set(self.rules["light_by_complexity"].get(profile["complexity"]["tier"], []))
        light = sorted((a for a in self.area_ids() if a in light_set and applicability[a] != "deferred"),
                       key=self._area_sort)
        focus = self._focus(profile)
        for area_id in focus:
            # A focus area is normally pulled back in as conditional, but not when a tailoring rule
            # put it out of scope on purpose: the stage or the team size is the stronger argument.
            if area_id in tailored:
                continue
            if area_id in applicability and applicability[area_id] == "deferred":
                applicability[area_id] = "conditional"
                conditional.setdefault(area_id, []).append(
                    f"{profile['purpose']['tier']} implies this area carries the product")

        roles = self._roles(required)
        coverage = self._coverage(roles)
        gates = self._gates(required, conditional)
        unknowns = self._unknowns(resolved)
        risks = self._risks(required, archetype)
        actions = self._actions(required, roles)[:limit_actions]

        return {
            "version": 1,
            "idea": idea.strip(),
            "archetype": self._archetype_block(archetype, candidates, confidence),
            "profile": profile,
            "answers": resolved,
            "inferred": {qid: info for qid, info in inferred.items() if not answers.get(qid)},
            "area_states": applicability,
            "reasons": dict(self._reasons(resolved)),
            "conditional": dict(sorted(conditional.items())),
            "required": required,
            "light": light,
            "deferred": deferred,
            "deferred_triggers": {area_id: deferred_why[area_id] for area_id in deferred if area_id in deferred_why},
            "focus": focus,
            "counts": {
                "required": len(required), "light": len(light), "conditional": len(conditional),
                "deferred": len(deferred), "gates": len(gates), "roles": len(roles),
            },
            "gates": gates,
            "roles": roles,
            "coverage": coverage,
            "risks": risks,
            "unknowns": unknowns,
            "actions": actions,
            "questions": self.questions,
            "questions_asked": [q["id"] for q in self.questions if not resolved.get(q["id"])],
        }

    # ------------------------------------------------------------------ internals
    def _confidence(self, candidates: List[dict]) -> dict:
        if not candidates:
            return {"level": "none", "note": "No archetype matched; the profile below is a default, not a reading."}
        top = candidates[0]["score"]
        second = candidates[1]["score"] if len(candidates) > 1 else 0
        if second and second / top > 0.85:
            level = "ambiguous"
            note = (f"{candidates[0]['archetype']['name']} and {candidates[1]['archetype']['name']} "
                    "score almost the same — pick one, or answer the profile questions to settle it.")
        elif top < 8:
            level = "weak"
            note = "Only a loose match. Treat the archetype as a starting point, not a classification."
        else:
            level = "good"
            note = f"Matched on: {', '.join(candidates[0]['matched'][:6])}."
        return {"level": level, "score": top, "note": note}

    def _archetype_block(self, archetype, candidates, confidence) -> dict:
        if not archetype:
            return {"name": "", "family": "", "complexity": "", "assurance": "", "purpose": "",
                    "deep_areas": [], "classic_failure": "", "definition": "",
                    "candidates": [], "confidence": confidence}
        return {
            "name": archetype["name"], "family": archetype["family"],
            "complexity": archetype["complexity"], "assurance": archetype["assurance"],
            "purpose": archetype["purpose"], "deep_areas": archetype["deep_areas"],
            "classic_failure": archetype["classic_failure"], "definition": archetype["definition"],
            "candidates": [{"name": c["archetype"]["name"], "score": c["score"],
                            "matched": c["matched"]} for c in candidates],
            "confidence": confidence,
        }

    def _profile(self, archetype, answers) -> dict:
        """Tiers come from what the answers oblige, not from the archetype.

        The atlas describes what an archetype usually looks like at its most serious; planning for
        that by default over-scopes a small product. So the atlas tier is shown as a prior, and a
        gap of two steps or more is named rather than silently applied or silently ignored.
        """
        tiers = {}
        for axis, key in (("C", "complexity"), ("A", "assurance"), ("P", "purpose")):
            config = self.rules["tiers"][key]
            tier = config["default"]
            reasons = [f"baseline {tier}"]
            for floor in config["floors"]:
                if self._match(floor["when"], answers) and self._rank(axis, floor["min"]) > self._rank(axis, tier):
                    tier = floor["min"]
                    reasons.append(floor["why"])
            prior = (archetype or {}).get(key, "")
            tiers[key] = {"tier": tier, "reasons": reasons, "archetype_tier": prior}
            if prior and abs(self._rank(axis, prior) - self._rank(axis, tier)) >= 2:
                direction = "higher" if self._rank(axis, prior) > self._rank(axis, tier) else "lower"
                tiers[key]["note"] = (
                    f"The atlas rates this archetype {prior}, {direction} than your answers imply. "
                    + ("That rating assumes internet-scale operation; answer the scale question if you intend it."
                       if axis == "C" else
                       "That rating assumes the regulated, high-harm version of this product; correct any answer that understates it."
                       if axis == "A" else
                       "That rating assumes the software is central to the customer's operation; correct the shape if it is."))
        return {
            "complexity": tiers["complexity"], "assurance": tiers["assurance"], "purpose": tiers["purpose"],
            "card": (f"{tiers['complexity']['tier']} · {tiers['assurance']['tier']} · {tiers['purpose']['tier']}"),
        }

    @staticmethod
    def _rank(axis: str, tier: str) -> int:
        return TIER_ORDER[axis].index(tier)

    @staticmethod
    def _match(when: dict, answers: Dict[str, str]) -> bool:
        value = answers.get(when["q"])
        return bool(value) and value in when["in"]

    def _applicability(self, answers) -> tuple[Dict[str, str], Dict[str, List[str]], Dict[str, str], Set[str]]:
        states = dict.fromkeys(self.areas, "deferred")
        reasons: Dict[str, List[str]] = {}
        conditional: Dict[str, List[str]] = {}
        deferred_why: Dict[str, str] = {}

        from_spine = set()
        for area_id in self.rules["spine"]:
            if area_id in states:
                states[area_id] = "required"
                from_spine.add(area_id)
                reasons.setdefault(area_id, []).append("universal spine: every app plan needs this")

        required_by_trigger = set()
        for rule in self.rules["rules"]:
            question = rule["when"]["q"]
            if question not in answers:
                for area_id in rule["areas"]:
                    if area_id in states and states[area_id] == "deferred":
                        conditional.setdefault(area_id, []).append(
                            f"depends on the unanswered question “{self._question_text(question)}”")
                continue
            if self._match(rule["when"], answers):
                for area_id in rule["areas"]:
                    if area_id in states:
                        states[area_id] = "required"
                        required_by_trigger.add(area_id)
                        reasons.setdefault(area_id, []).append(rule["reason"])

        # A state and its explanation must agree: an area with a live trigger is conditional, not
        # deferred, and an area already required is not also "conditional".
        for area_id in list(conditional):
            if states[area_id] == "deferred":
                states[area_id] = "conditional"
            elif states[area_id] == "required":
                del conditional[area_id]

        # Tailoring runs last: the source framework says which areas a smaller team or an earlier stage
        # can legitimately defer. It can move a spine area, or one that is only "conditional" because
        # nobody answered its trigger — but never an area a stated answer made required, and never one
        # of the seven that "never scale down".
        protected = set(self.rules.get("never_defers") or [])
        deferred_by_rule = set()
        for rule in self.rules.get("defers") or []:
            if rule["when"]["q"] not in answers or not self._match(rule["when"], answers):
                continue
            for area_id in rule["areas"]:
                if area_id in protected or area_id not in states:
                    continue
                if area_id in required_by_trigger:
                    continue
                states[area_id] = "deferred"
                deferred_by_rule.add(area_id)
                deferred_why[area_id] = rule["reason"]
                conditional.pop(area_id, None)
                reasons.pop(area_id, None)

        # Everything still deferred keeps the sentence that would bring it back. A conditional area
        # whose trigger nobody has met is out of scope, and the plan says what would change that —
        # rather than listing every conditional area as "maybe" in every plan.
        for area in self.data["areas"]:
            area_id = area["id"]
            if (states[area_id] == "deferred" and area["type"] == "C"
                    and area_id not in deferred_by_rule):
                deferred_why[area_id] = area["trigger"] or "a rule this plan has not met"
        return states, conditional, deferred_why, deferred_by_rule

    def _check_answers(self, answers: Dict[str, str]) -> None:
        """An answer that is not an option is a typo, and a silent typo is a wrong plan."""
        known = {q["id"]: q for q in self.questions}
        for qid, value in answers.items():
            question = known.get(qid)
            if question is None:
                raise ValueError(f"unknown question {qid!r}; questions: {', '.join(sorted(known))}")
            allowed = [option["value"] for option in question["options"]]
            if value not in allowed:
                raise ValueError(f"{qid}={value!r} is not an option; choose one of {', '.join(allowed)}")

    def area_ids(self) -> List[str]:
        return list(self.areas.keys())

    def _reasons(self, answers) -> Dict[str, List[str]]:
        out: Dict[str, List[str]] = {}
        for area_id in self.rules["spine"]:
            out.setdefault(area_id, []).append("universal spine")
        for rule in self.rules["rules"]:
            if self._match(rule["when"], answers):
                for area_id in rule["areas"]:
                    out.setdefault(area_id, []).append(rule["reason"])
        return out

    def _question_text(self, qid: str) -> str:
        return next((q["text"] for q in self.questions if q["id"] == qid), qid)

    def _focus(self, profile) -> List[str]:
        assurance = self.rules["depth_by_assurance"].get(profile["assurance"]["tier"], [])
        purpose = self.rules["depth_by_purpose"].get(profile["purpose"]["tier"], [])
        seen, out = set(), []
        for area_id in purpose + assurance:
            if area_id not in seen:
                seen.add(area_id)
                out.append(area_id)
        return out

    def _area_sort(self, area_id: str):
        area = self.areas.get(area_id)
        if not area:
            return (9, 99, area_id)
        return (area["layer"], int(re.sub(r"\D", "", area_id) or 0), area_id)

    def _roles(self, required: Sequence[str]) -> List[dict]:
        counts: Dict[str, int] = {}
        for area_id in required:
            role = self.areas[area_id]["role"]
            if role:
                counts[role] = counts.get(role, 0) + 1
        catalogue = self._catalogue_roles()
        total = max(sum(counts.values()), 1)
        # Largest remainder, so the shares add up to 100 instead of 100 ± rounding noise.
        shares = {role_id: 100 * count / total for role_id, count in counts.items()}
        floors = {role_id: int(value) for role_id, value in shares.items()}
        order = sorted(shares, key=lambda role_id: (-(shares[role_id] - floors[role_id]), role_id))
        for role_id in order[: 100 - sum(floors.values())]:
            floors[role_id] += 1
        out = []
        for role_id, count in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])):
            meta = catalogue.get(role_id, {})
            out.append({
                "id": role_id, "role": meta.get("role") or self.areas_for_role_label(role_id),
                "family": meta.get("family", ""), "primary_pack": meta.get("primary_pack", ""),
                "areas": count, "share": floors[role_id],
            })
        return out

    def areas_for_role_label(self, role_id: str) -> str:
        return next((a["roleLabel"] for a in self.data["areas"] if a["role"] == role_id), role_id)

    def _catalogue_roles(self) -> Dict[str, dict]:
        from router.data import load
        if not hasattr(self, "_roles_cache"):
            self._roles_cache = {role["role_id"]: role for role in load().roles}
        return self._roles_cache

    def _coverage(self, roles: List[dict]) -> dict:
        """Which capability domains the plan's roles engage, and which have nobody."""
        from router.data import load
        if not hasattr(self, "_catalogue"):
            self._catalogue = load()
        catalogue = self._catalogue
        engaged = {role["primary_pack"].replace("-20", "") for role in roles if role["primary_pack"]}
        engaged |= {r["secondary_pack"].replace("-20", "") for r in roles if r.get("secondary_pack")}
        domains = []
        for code in [c for c in catalogue.packs() if c != "AGENT"]:
            packs = catalogue.pack(code)
            domains.append({
                "code": code, "domain": packs[0].domain if packs else code,
                "covered": code in engaged,
                "opener": [{"name": row.name, "url": row.url, "licence": row.licence,
                            "maintenance": row.maintenance} for row in packs[:3]],
            })
        gaps = [d["code"] for d in domains if not d["covered"]]
        return {"verified": catalogue.verified_on(), "domains": domains, "gaps": gaps}

    def _gates(self, required: Sequence[str], conditional: Dict[str, List[str]]) -> List[dict]:
        required_set = set(required)
        out = []
        for gate in self.gates:
            rows = []
            for row in gate["rows"]:
                hit = [a for a in row["areas"] if a in required_set]
                pending = [a for a in row["areas"] if a in conditional]
                if row["areas"] and not hit and not pending:
                    continue
                listed = ", ".join(pending)
                if hit and not pending:
                    kind, status = "standard", "in scope — evidence required"
                elif hit:
                    kind, status = "partial", f"{listed} must also fire"
                else:
                    kind, status = "conditional", f"only if {listed} {'fire' if len(pending) > 1 else 'fires'}"
                rows.append({**row, "applies_to": hit, "blocked_by": pending,
                             "status": status, "status_kind": kind})
            if rows:
                out.append({"id": gate["id"], "title": gate["title"],
                            "question": gate["question"], "rows": rows})
        return out

    def _unknowns(self, answers) -> List[dict]:
        guidance = self.rules["unknown_guidance"]
        out = []
        for question in self.questions:
            if answers.get(question["id"]):
                continue
            out.append({
                "question": question["text"], "id": question["id"],
                "how_to_resolve": guidance.get(question["id"], "Decide it and write the answer down."),
                "core": bool(question.get("core")),
            })
        out.sort(key=lambda u: (not u["core"], u["id"]))
        return out

    def _risks(self, required: Sequence[str], archetype) -> List[dict]:
        out, seen = [], set()
        if archetype:
            out.append({"area": "archetype", "risk": archetype["classic_failure"],
                        "source": f"{archetype['name']} — the classic failure of this archetype"})
            seen.add(archetype["classic_failure"])
        for area_id in required:
            area = self.areas[area_id]
            risk = (area.get("risks") or "").strip()
            if not risk or risk in seen:
                continue
            seen.add(risk)
            out.append({"area": area_id, "risk": risk, "source": f"{area_id} {area['title']}"})
            if len(out) >= 15:
                break
        return out

    def _actions(self, required: Sequence[str], roles: List[dict]) -> List[dict]:
        """Order the work by gate, then by area number: the stuff that unblocks the rest."""
        gate_areas = []
        seen = set()
        for gate in self.gates[:5]:
            for row in gate["rows"]:
                for area_id in row["areas"]:
                    if area_id in required and area_id not in seen:
                        seen.add(area_id)
                        gate_areas.append((gate["id"], area_id, row["required"]))
        out = []
        for gate_id, area_id, required_for in gate_areas:
            area = self.areas[area_id]
            out.append({
                "gate": gate_id, "area": area_id, "title": area["title"],
                "action": area.get("requirement") or area.get("purpose") or area["title"],
                "evidence": area.get("evidence", ""),
                "owner": area.get("roleLabel", ""),
                "unblocks": required_for,
            })
        return out


def plan(idea: str, answers: Optional[Dict[str, str]] = None, data: Optional[dict] = None) -> dict:
    return Planner(data).plan(idea, answers)


if __name__ == "__main__":
    import json
    result = plan(" ".join(sys.argv[1:]) or "a marketplace for local farm produce")
    print(json.dumps({k: result[k] for k in ("idea", "profile", "counts")}, indent=2))
