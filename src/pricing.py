"""
Deterministic pricing for a build plan, calibrated to Digital Jaywalking's
own pricing tiers (see CORE/1-VENTURES/Digital-Jaywalking/MAOS and the main
brand guide's $5,000 Custom Build floor).

This runs as plain Python, not a model call - the numbers stay consistent,
auditable, and free to recompute whenever a build plan changes. BuildPlanner
ranks and sequences; this module only prices what it already decided.
"""

TIER_RANGES = {
    "component": (250, 750),
    "layer": (1500, 3500),
    "system": (5000, 10000),
    "consulting": (300, 600),
}

TIER_DESCRIPTIONS = {
    "component": "One small, single-purpose piece - a component template.",
    "layer": "A multi-part build with real logic behind it.",
    "system": "A full custom system built around your workflow.",
    "consulting": "A working conversation, not code - flat per session (or $150-300/hr).",
}

RECURRING_RANGE = (300, 800)  # per month, only when a build has real ongoing service

RECURRING_KEYWORDS = [
    "hosting", "monitoring", "scheduled", "ongoing", "subscription",
    "monthly", "scraping", "scraper", "cron", "recurring", "server",
    "deployed", "always-on", "daily digest", "daily briefing",
]

# Only phrases that unambiguously mean "a conversation, not a build".
# Bare words like "audit" or "review" show up inside real build names
# (e.g. "Multi-Location Audit" as part of a data pipeline) and must not
# demote a real build to session pricing.
CONSULTING_KEYWORDS = [
    "workshop", "working session", "strategy session", "discovery call",
    "consulting", "conversation", "review meeting",
]


def _classify_tier(item: dict) -> str:
    name = (item.get("name") or "").lower()
    what = (item.get("what_it_is") or "").lower()
    effort = (item.get("effort") or "").lower()

    # Effort wins: anything that takes a week or more is a build being
    # delivered, whatever its name suggests.
    if "large" in effort:
        return "system"
    if "medium" in effort:
        return "layer"

    if any(k in name or k in what for k in CONSULTING_KEYWORDS):
        return "consulting"
    if "small" in effort:
        return "component"
    return "layer"


def _has_recurring_component(item: dict) -> bool:
    text = f"{item.get('name', '')} {item.get('what_it_is', '')} {item.get('why_now', '')}".lower()
    return any(k in text for k in RECURRING_KEYWORDS)


def _format_range(low: int, high: int, suffix: str = "") -> str:
    if low == high:
        return f"${low:,}{suffix}"
    return f"${low:,}-${high:,}{suffix}"


def price_build_item(item: dict) -> dict:
    """Price one recommended_builds item from a BuildPlanner result."""
    tier = _classify_tier(item)
    low, high = TIER_RANGES[tier]

    recurring = None
    if tier != "consulting" and _has_recurring_component(item):
        r_low, r_high = RECURRING_RANGE
        recurring = {
            "low": r_low,
            "high": r_high,
            "unit": "month",
            "display": _format_range(r_low, r_high, "/mo"),
        }

    return {
        "name": item.get("name"),
        "tier": tier,
        "tier_description": TIER_DESCRIPTIONS[tier],
        "price_low": low,
        "price_high": high,
        "price_display": _format_range(low, high),
        "recurring": recurring,
    }


def price_build_plan(build_plan: dict, discount_percent: float = 0, discount_label: str = "") -> dict:
    """Price every item in a build plan, plus a total if built together.

    discount_percent applies to one-time build cost only, not recurring
    monthly cost - recurring numbers largely pass through real ongoing
    costs (hosting, SMS, API usage), which don't get cheaper for a
    discounted client.
    """
    discount_percent = max(0, min(100, discount_percent or 0))
    multiplier = 1 - (discount_percent / 100)

    items = build_plan.get("recommended_builds") or []
    priced_items = []
    for item in items:
        priced = price_build_item(item)
        if discount_percent:
            priced["list_price_low"] = priced["price_low"]
            priced["list_price_high"] = priced["price_high"]
            priced["list_price_display"] = priced["price_display"]
            priced["price_low"] = round(priced["price_low"] * multiplier)
            priced["price_high"] = round(priced["price_high"] * multiplier)
            priced["price_display"] = _format_range(priced["price_low"], priced["price_high"])
            priced["discount_percent"] = discount_percent
        priced_items.append(priced)

    total_low = sum(p["price_low"] for p in priced_items)
    total_high = sum(p["price_high"] for p in priced_items)

    recurring_items = [p for p in priced_items if p["recurring"]]
    recurring_low = sum(p["recurring"]["low"] for p in recurring_items)
    recurring_high = sum(p["recurring"]["high"] for p in recurring_items)

    total = {
        "price_low": total_low,
        "price_high": total_high,
        "price_display": _format_range(total_low, total_high),
        "recurring_low": recurring_low,
        "recurring_high": recurring_high,
        "recurring_display": _format_range(recurring_low, recurring_high, "/mo") if recurring_items else None,
        "item_count": len(priced_items),
    }

    if discount_percent:
        list_low = sum(p["list_price_low"] for p in priced_items)
        list_high = sum(p["list_price_high"] for p in priced_items)
        total["list_price_low"] = list_low
        total["list_price_high"] = list_high
        total["list_price_display"] = _format_range(list_low, list_high)
        total["discount_percent"] = discount_percent
        total["discount_label"] = discount_label or f"{discount_percent:g}% discount"

    return {
        "items": priced_items,
        "total": total,
        "tier_reference": {
            tier: f"{_format_range(low, high)} - {TIER_DESCRIPTIONS[tier]}"
            for tier, (low, high) in TIER_RANGES.items()
        },
    }
