"""
Welcome Packet Generator
The post-sale document: what we are building, how it works, how to get
started - sent once a client has agreed to move forward.
"""

from datetime import datetime
from branding import FONT_LINKS, BASE_CSS, esc


def _bullets(items: list) -> str:
    if not items:
        return "<li>Nothing specific noted yet.</li>"
    return "".join(f"<li>{esc(item)}</li>" for item in items)


def _step_list(steps: list) -> str:
    if not steps:
        return "<li>Details to follow.</li>"
    return "".join(f"<li>{esc(step)}</li>" for step in steps)


def _build_item_card(item: dict) -> str:
    name = esc(item.get("name", "Untitled"))
    what = esc(item.get("what_it_is", ""))
    return f"""
        <div class="build-card">
            <h3>{name}</h3>
            <p>{what}</p>
        </div>
    """


def generate_welcome_packet(project_data: dict) -> str:
    req = project_data.get("requirements", {}) or {}
    arch = project_data.get("architecture", {}) or {}
    build_plan = project_data.get("build_plan", {}) or {}

    client_name = esc(req.get("client_name", "there"))
    system_name = esc(arch.get("system_name", "Your system"))
    tech_stack = arch.get("tech_stack", []) or []
    api_integrations = arch.get("api_integrations", []) or []
    implementation_phases = arch.get("implementation_phases", []) or []
    recommended_builds = build_plan.get("recommended_builds", []) or []

    tech_html = "".join(f'<span class="pill">{esc(tech)}</span>' for tech in tech_stack) or "<p>Tech stack to be finalized.</p>"
    builds_html = "".join(_build_item_card(item) for item in recommended_builds) or "<p>Build list to follow.</p>"

    now = datetime.now()
    today = f"{now.strftime('%B')} {now.day}, {now.strftime('%Y')}"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Welcome, {client_name}</title>
    {FONT_LINKS}
    <style>
        {BASE_CSS}

        .wrap {{ max-width: 760px; margin: 0 auto; padding: 64px 24px 100px; }}

        .masthead {{ margin-bottom: 48px; }}
        .masthead h1 {{ font-size: clamp(32px, 5vw, 44px); line-height: 1.05; margin-bottom: 8px; }}
        .masthead .meta {{ color: var(--slate); font-size: 14px; }}

        .section {{ margin: 48px 0; }}
        .section h2 {{ font-size: clamp(22px, 3.2vw, 28px); margin-bottom: 16px; }}

        ul.plain {{ list-style: none; }}
        ul.plain li {{
            padding: 12px 16px;
            margin: 8px 0;
            background: var(--paper);
            border-radius: 6px;
            border-left: 3px solid var(--stone);
        }}

        ol.steps {{ list-style: none; counter-reset: step; }}
        ol.steps li {{
            counter-increment: step;
            position: relative;
            padding: 14px 16px 14px 48px;
            margin: 8px 0;
            background: #ffffff;
            border: 1px solid var(--stone);
            border-radius: 6px;
        }}
        ol.steps li::before {{
            content: counter(step);
            position: absolute;
            left: 14px;
            top: 50%;
            transform: translateY(-50%);
            width: 22px;
            height: 22px;
            border-radius: 50%;
            background: var(--ink);
            color: var(--bone);
            font-family: 'JetBrains Mono', monospace;
            font-size: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
        }}

        .build-grid {{ display: grid; gap: 12px; }}
        .build-card {{
            background: #ffffff;
            border: 1px solid var(--stone);
            border-radius: 8px;
            padding: 18px;
        }}
        .build-card h3 {{ font-size: 16px; margin-bottom: 4px; }}
        .build-card p {{ color: var(--slate); font-size: 14px; margin-bottom: 0; }}

        .pill-row {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }}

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
            <span class="eyebrow">Welcome</span>
            <h1>Welcome to working with us, {client_name}</h1>
            <p class="meta">{system_name} &middot; {today}</p>
        </div>

        <div class="section">
            <h2>What we heard</h2>
            <ul class="plain">{_bullets(req.get('pain_points', []))}</ul>
        </div>

        <div class="section">
            <h2>What we are building</h2>
            <div class="build-grid">{builds_html}</div>
        </div>

        <div class="section">
            <h2>How it is built</h2>
            <div class="pill-row">{tech_html}</div>
            {f'<h3 style="margin-top:20px; font-size:16px;">Integrations</h3><ul class="plain">{_bullets(api_integrations)}</ul>' if api_integrations else ''}
        </div>

        {f'''<div class="section">
            <h2>Build order</h2>
            <ol class="steps">{_step_list(implementation_phases)}</ol>
        </div>''' if implementation_phases else ''}

        <div class="section">
            <h2>What is next</h2>
            <ol class="steps">
                <li>We confirm scope and schedule the first working session.</li>
                <li>We build and check in as each piece is ready, not all at once at the end.</li>
                <li>Once something is running, we walk you through it before moving to the next piece.</li>
            </ol>
        </div>

        <div class="signoff">
            <p>We build tools, automations, and operational systems the way we would want to use them ourselves. Your data, your keys, your rules. No lock-in.</p>
        </div>
    </div>
</body>
</html>"""
