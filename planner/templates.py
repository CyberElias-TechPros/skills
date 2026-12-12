"""Starting points that are honest about what they cost in scope.

Ten ideas, each with the answers that go with it, so "start from a template" produces a real plan in
one step instead of a blank box. There is no gallery of other people's plans and no marketplace: the
supply is these, curated and tested, and each one states the scope it will produce — computed by the
same engine, not estimated.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Any, Dict, List, Optional

TEMPLATES: List[dict] = [
    {"id": "marketplace", "name": "Two-sided marketplace",
     "idea": "a marketplace where farmers sell produce directly to restaurants, with delivery and payments",
     "answers": {"nature": "marketplace", "money": "payments", "scale": "thousands"},
     "why": "The framework's hardest archetype: two sides, money, disputes. Start here if you want to see "
            "how much a marketplace really obliges."},
    {"id": "internal-tool", "name": "Internal operations tool",
     "idea": "an internal tool that lets our operations team plan deliveries and close tickets without spreadsheets",
     "answers": {"nature": "internal", "scale": "thousands", "team": "small"},
     "why": "Small scope, real users, no market risk — the fastest honest first plan."},
    {"id": "saas", "name": "B2B SaaS subscription",
     "idea": "a subscription tool that helps small law firms track client deadlines and never miss a filing",
     "answers": {"nature": "b2b", "money": "payments", "tenancy": "org", "scale": "thousands"},
     "why": "Subscription, tenancy and churn: the commercial questions arrive early."},
    {"id": "health", "name": "Health or clinical product",
     "idea": "a health app where patients record symptoms and share them with their clinician between visits",
     "answers": {"nature": "consumer", "personal_data": "special", "harm": "physical", "scale": "thousands"},
     "why": "Assurance moves to the top: data protection, clinical safety and evidence-heavy gates."},
    {"id": "ai-tool", "name": "AI-assisted workflow",
     "idea": "a tool that summarises long documents for analysts and flags the parts that need a human decision",
     "answers": {"nature": "b2b", "ai": "generative", "personal_data": "personal", "scale": "thousands"},
     "why": "Model risk, evaluation and human oversight land in scope, which is the part usually skipped."},
    {"id": "fintech", "name": "Payments or regulated finance",
     "idea": "a service that lets small shops take card payments and see their cash flow the same day",
     "answers": {"nature": "consumer", "money": "holds", "harm": "financial", "scale": "millions"},
     "why": "Money movement, KYC and audit: the assurance tier is the highest the framework has."},
    {"id": "mobile-consumer", "name": "Consumer mobile app",
     "idea": "a mobile app that helps new runners train without injury and stay motivated",
     "answers": {"nature": "consumer", "distribution": "stores", "scale": "millions"},
     "why": "Distribution, retention and store review, with consumer-scale data duties."},
    {"id": "developer-tool", "name": "Developer tool or API",
     "idea": "a command-line tool and API that lints infrastructure code and explains each finding",
     "answers": {"nature": "infrastructure", "distribution": "open_source", "scale": "thousands"},
     "why": "Documentation, versioning and support are the product; scope is unusually flat."},
    {"id": "education", "name": "Education or training",
     "idea": "a platform where tutors set work and students submit it, with progress visible to parents",
     "answers": {"nature": "consumer", "minors": "yes", "personal_data": "sensitive", "scale": "thousands"},
     "why": "Minors, safeguarding and accessibility are in scope from the first gate."},
    {"id": "climate-data", "name": "Data or analytics product",
     "idea": "a dashboard that turns public climate data into land-risk reports for insurers",
     "answers": {"nature": "b2b", "distribution": "enterprise", "scale": "thousands"},
     "why": "Data provenance, licensing and the honesty of a model are the central risks."},
]


@lru_cache(maxsize=4)
def _scope(index: int) -> tuple:
    """Run the engine once per template per process: the scope shown is the scope that will be produced."""
    from planner.engine import Planner

    template = TEMPLATES[index]
    plan = Planner().plan(template["idea"], template["answers"])
    return (plan["counts"]["required"], plan["counts"]["conditional"], plan["counts"]["deferred"],
            len(plan["roles"]), plan["profile"]["card"], plan["archetype"]["name"])


def list_templates() -> List[Dict[str, Any]]:
    out = []
    for index, template in enumerate(TEMPLATES):
        required, conditional, deferred, roles, card, archetype = _scope(index)
        out.append({**template, "scope": {"required": required, "conditional": conditional,
                                          "deferred": deferred, "roles": roles},
                    "profile": card, "archetype": archetype})
    return out


def get(template_id: str) -> Optional[Dict[str, Any]]:
    return next((item for item in list_templates() if item["id"] == template_id), None)
