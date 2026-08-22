"""
Shared Digital Jaywalking visual identity for generated client documents
(proposals, welcome packets) and the SignalFlow working dashboard.

Source of truth: CORE/1-VENTURES/Digital-Jaywalking/digital-jaywalking.md
"""

import html


def esc(value) -> str:
    """Escape a value for safe interpolation into generated HTML.

    Everything rendered into a document originates, however indirectly,
    from an uploaded transcript we do not control. Escaping here is what
    stops a transcript from planting script into a document that gets
    opened in a browser or emailed to a client.
    """
    if value is None:
        return ""
    return html.escape(str(value), quote=True)

COLORS = {
    "bone": "#FAFAF7",
    "paper": "#F0EEE6",
    "stone": "#D6D2C4",
    "slate": "#6B6862",
    "ink": "#1F1F1C",
    "ink_soft": "#2C2C29",
    "signal": "#FF5C2A",
    "signal_text": "#BF3D14",
    "muted": "#A8A6A0",
}

FONT_LINKS = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '    <link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;600&'
    'family=Inter:wght@400;500&family=JetBrains+Mono:wght@500;600&display=swap" rel="stylesheet">'
)

# Base rules shared by every generated document. Callers append their own
# layout-specific CSS after this in the same <style> block.
BASE_CSS = """
:root {
    --bone: #FAFAF7;
    --paper: #F0EEE6;
    --stone: #D6D2C4;
    --slate: #6B6862;
    --ink: #1F1F1C;
    --ink-soft: #2C2C29;
    --signal: #FF5C2A;
    --signal-text: #BF3D14;
    --muted: #A8A6A0;
}

* { margin: 0; padding: 0; box-sizing: border-box; }

body {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    background: var(--bone);
    color: var(--ink);
    line-height: 1.65;
    font-size: 15px;
}

h1, h2, h3, h4 {
    font-family: 'Inter Tight', -apple-system, sans-serif;
    font-weight: 500;
    letter-spacing: -0.02em;
    color: var(--ink);
}

p { margin-bottom: 12px; }

a { color: var(--signal-text); }

.eyebrow {
    font-family: 'JetBrains Mono', monospace;
    font-weight: 500;
    font-size: 12px;
    letter-spacing: 1.8px;
    text-transform: uppercase;
    color: var(--signal-text);
    display: block;
    margin-bottom: 10px;
}

.card {
    background: #ffffff;
    border: 1px solid var(--stone);
    border-radius: 8px;
    padding: 24px;
}

.btn {
    display: inline-block;
    background: var(--ink);
    color: var(--bone);
    border: none;
    padding: 14px 28px;
    font-family: 'Inter Tight', sans-serif;
    font-weight: 500;
    font-size: 15px;
    border-radius: 6px;
    cursor: pointer;
    text-decoration: none;
    transition: transform 150ms ease, border-color 150ms ease;
}

.btn.accent {
    background: var(--signal);
    color: var(--bone);
}

.pill {
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    letter-spacing: 1px;
    text-transform: uppercase;
    padding: 4px 10px;
    border-radius: 12px;
    border: 1px solid var(--stone);
    color: var(--slate);
    white-space: nowrap;
}

.pill.dark { background: var(--ink); color: var(--bone); border-color: var(--ink); }
.pill.accent { background: var(--paper); color: var(--signal-text); border-color: var(--stone); }

@media print {
    body { background: white; }
    .no-print { display: none; }
}
"""
