"""
Proposal Generator
The pre-sale document: what we heard, what we recommend, priced options.
Goes out before any work is agreed to - never claims work is already done.
"""

from datetime import datetime
from branding import FONT_LINKS, BASE_CSS, esc


def _bullets(items: list) -> str:
    if not items:
        return "<li>Nothing specific noted.</li>"
    return "".join(f"<li>{esc(item)}</li>" for item in items)


def _tier_pill_class(tier: str) -> str:
    return {
        "component": "pill",
        "layer": "pill accent",
        "system": "pill dark",
        "consulting": "pill",
    }.get(tier, "pill")


def _option_card(build_item: dict, priced_item: dict) -> str:
    name = esc(build_item.get("name", "Untitled"))
    what = esc(build_item.get("what_it_is", ""))
    why = esc(build_item.get("why_now", ""))
    tier = esc(priced_item.get("tier", "layer"))
    price = esc(priced_item.get("price_display", ""))
    recurring = priced_item.get("recurring")
    recurring_html = (
        f'<p class="recurring">Plus {esc(recurring["display"])} once it is running.</p>'
        if recurring else ""
    )

    return f"""
        <div class="option-card">
            <div class="option-head">
                <h3>{name}</h3>
                <span class="{_tier_pill_class(priced_item.get("tier", "layer"))}">{tier}</span>
            </div>
            <p class="option-price">{price}</p>
            {recurring_html}
            <p>{what}</p>
            <p class="option-why">{why}</p>
        </div>
    """


def generate_proposal(project_data: dict) -> str:
    req = project_data.get("requirements", {})
    build_plan = project_data.get("build_plan", {}) or {}
    pricing = project_data.get("pricing", {}) or {}

    client_name = esc(req.get("client_name", "there"))
    business_type = esc(req.get("business_type", ""))
    pain_points = req.get("pain_points", [])
    recommended_builds = build_plan.get("recommended_builds", []) or []
    priced_items = pricing.get("items", []) or []
    total = pricing.get("total", {})
    rationale = esc(build_plan.get("build_order_rationale", ""))
    start_here = esc(build_plan.get("start_here", ""))

    options_html = "".join(
        _option_card(build_item, priced_item)
        for build_item, priced_item in zip(recommended_builds, priced_items)
    )

    total_recurring_html = (
        f'<p class="total-recurring">Plus {esc(total["recurring_display"])} for anything running on an ongoing basis.</p>'
        if total.get("recurring_display") else ""
    )

    now = datetime.now()
    today = f"{now.strftime('%B')} {now.day}, {now.strftime('%Y')}"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Proposal for {client_name}</title>
    {FONT_LINKS}
    <style>
        {BASE_CSS}

        .wrap {{ max-width: 760px; margin: 0 auto; padding: 64px 24px 100px; }}

        .masthead {{ margin-bottom: 48px; }}
        .masthead h1 {{ font-size: clamp(32px, 5vw, 44px); line-height: 1.05; margin-bottom: 8px; }}
        .masthead .meta {{ color: var(--slate); font-size: 14px; }}

        .section {{ margin: 48px 0; }}
        .section h2 {{ font-size: clamp(24px, 3.5vw, 30px); margin-bottom: 16px; }}

        ul.plain {{ list-style: none; }}
        ul.plain li {{
            padding: 12px 16px;
            margin: 8px 0;
            background: var(--paper);
            border-radius: 6px;
            border-left: 3px solid var(--stone);
        }}

        .rationale-box {{
            background: var(--paper);
            border-left: 3px solid var(--signal);
            border-radius: 6px;
            padding: 20px;
            margin-bottom: 16px;
        }}

        .start-here {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 13px;
            letter-spacing: 0.5px;
            color: var(--signal-text);
            margin-top: 12px;
        }}

        .options-grid {{ display: grid; gap: 16px; }}

        .option-card {{
            background: #ffffff;
            border: 1px solid var(--stone);
            border-radius: 8px;
            padding: 22px;
        }}

        .option-head {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
            margin-bottom: 6px;
        }}

        .option-head h3 {{ font-size: 18px; }}

        .option-price {{
            font-family: 'Inter Tight', sans-serif;
            font-weight: 600;
            font-size: 20px;
            color: var(--ink);
            margin-bottom: 4px;
        }}

        .recurring {{ font-size: 13px; color: var(--slate); margin-bottom: 8px; }}

        .option-why {{ color: var(--slate); font-size: 14px; font-style: italic; }}

        .total-box {{
            background: var(--ink);
            color: var(--bone);
            border-radius: 8px;
            padding: 28px;
            margin-top: 24px;
        }}

        .total-box .eyebrow {{ color: var(--signal); }}
        .total-box .total-price {{ font-family: 'Inter Tight', sans-serif; font-weight: 600; font-size: 30px; }}
        .total-box .total-recurring {{ color: var(--muted); font-size: 14px; margin-top: 6px; }}
        .total-box p {{ color: var(--bone); }}

        .signoff {{
            margin-top: 64px;
            padding-top: 32px;
            border-top: 1px solid var(--stone);
            color: var(--slate);
        }}
    </style>
</head>
<body>
    <div class="wrap">
        <div class="masthead">
            <span class="eyebrow">Proposal</span>
            <h1>{client_name}</h1>
            <p class="meta">{business_type}{f' &middot; {today}' if today else ''}</p>
        </div>

        <div class="section">
            <h2>What we heard</h2>
            <ul class="plain">{_bullets(pain_points)}</ul>
        </div>

        <div class="section">
            <h2>What we recommend</h2>
            <div class="rationale-box">
                <p>{rationale or 'We recommend starting with the highest-impact piece and building outward from there.'}</p>
                {f'<p class="start-here">Start here &rarr; {start_here}</p>' if start_here else ''}
            </div>
        </div>

        <div class="section">
            <h2>Your options</h2>
            <p style="color:var(--slate); margin-bottom:20px;">Each one stands on its own. Start with one, or build the set.</p>
            <div class="options-grid">
                {options_html or '<p>No priced options for this run yet.</p>'}
            </div>

            <div class="total-box">
                <span class="eyebrow">If built together</span>
                <p class="total-price">{esc(total.get('price_display', 'N/A'))}</p>
                {total_recurring_html}
                <p style="margin-top:10px; color: var(--muted);">{int(total.get('item_count', 0) or 0)} pieces, priced individually above.</p>
            </div>
        </div>

        <div class="signoff">
            <p>We build tools, automations, and operational systems the way we'd want to use them ourselves. No subscriptions unless there is a real ongoing service behind them. No lock-in.</p>
            <p style="margin-top:12px;">Ready when you are.</p>
        </div>
    </div>
</body>
</html>"""
