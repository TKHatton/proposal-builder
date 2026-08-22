"""
Security regression tests.

Each test here corresponds to a real vulnerability that existed in this
codebase and was fixed. They exist so the fixes cannot silently regress.

Run with:  python -m pytest tests/test_security.py -v
"""

import sys
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pytest

from branding import esc
import proposal
import welcome_packet


# --------------------------------------------------------------------------
# Path traversal: model output and upload filenames both reach the filesystem
# --------------------------------------------------------------------------

TRAVERSAL_NAMES = [
    "../../../../evil.py",
    "..\\..\\..\\evil.py",
    "/etc/passwd",
    "C:\\Windows\\System32\\evil.py",
    "....//....//evil.py",
    "code/../../evil.py",
    "..",
    ".",
    "",
    None,
]


def test_safe_filename_strips_all_directory_components():
    from main import safe_filename
    for raw in TRAVERSAL_NAMES:
        out = safe_filename(raw)
        assert "/" not in out, f"{raw!r} -> {out!r} still contains a separator"
        assert "\\" not in out, f"{raw!r} -> {out!r} still contains a separator"
        assert out not in {"", ".", ".."}, f"{raw!r} -> {out!r}"


def test_safe_filename_output_cannot_escape_its_directory(tmp_path):
    from main import safe_filename
    base = tmp_path / "code"
    base.mkdir()
    for raw in TRAVERSAL_NAMES:
        target = (base / safe_filename(raw)).resolve()
        assert base.resolve() in target.parents, f"{raw!r} escaped to {target}"


def test_safe_filename_forces_known_extensions():
    from main import safe_filename, ALLOWED_GENERATED_EXTENSIONS
    for raw in ["payload.bat", "run.ps1", "thing.exe", "shortcut.lnk"]:
        out = safe_filename(raw, allowed_extensions=ALLOWED_GENERATED_EXTENSIONS)
        assert out.endswith(".txt"), f"{raw!r} -> {out!r} kept an executable extension"


def test_safe_filename_preserves_legitimate_names():
    from main import safe_filename, ALLOWED_GENERATED_EXTENSIONS
    for raw in ["main.py", "README.md", "requirements.txt", ".env.example"]:
        assert safe_filename(raw, allowed_extensions=ALLOWED_GENERATED_EXTENSIONS) == raw


def test_code_block_parser_rejects_path_segments():
    from main import parse_code_files
    poisoned = "## `../../../../evil.py`\n\n```python\nprint('x')\n```\n"
    for f in parse_code_files(poisoned):
        assert "/" not in f["filename"]
        assert ".." not in f["filename"]


# --------------------------------------------------------------------------
# Stored XSS: transcript content reaches generated client documents
# --------------------------------------------------------------------------

XSS_PAYLOADS = [
    '<script>alert(1)</script>',
    '<img src=x onerror=alert(1)>',
    '"><script>alert(1)</script>',
    "<b onmouseover=alert(1)>hi</b>",
    '</p><svg/onload=alert(1)>',
    "javascript:alert(1)",
]

class _MarkupAuditor(HTMLParser):
    """Parse generated HTML and record anything executable.

    Substring matching is not good enough here: correctly escaped text like
    '&lt;svg/onload=x&gt;' contains 'onload=' but is inert. What matters is
    whether the payload became a real element or a real attribute.
    """

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.script_elements = []
        self.event_handlers = []
        self.js_urls = []

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "svg", "img", "iframe", "object", "embed"}:
            self.script_elements.append(tag)
        for name, value in attrs:
            if name.lower().startswith("on"):
                self.event_handlers.append((tag, name))
            if value and value.strip().lower().startswith("javascript:"):
                self.js_urls.append((tag, name))

    handle_startendtag = handle_starttag


def _audit(html: str) -> _MarkupAuditor:
    auditor = _MarkupAuditor()
    auditor.feed(html)
    return auditor


def _clean_bundle() -> dict:
    """A bundle with no attacker-controlled content, so its audit result is
    the baseline of legitimate static handlers (e.g. our own PDF button's
    onclick) that a poisoned render is allowed to also contain."""
    return _poisoned_bundle("ordinary text, nothing unusual")


def _baseline(generator_fn):
    return _audit(generator_fn(_clean_bundle()))


def _assert_no_new_risk(payload_audit: _MarkupAuditor, baseline_audit: _MarkupAuditor, payload: str, label: str):
    new_elements = set(payload_audit.script_elements) - set(baseline_audit.script_elements)
    new_handlers = set(payload_audit.event_handlers) - set(baseline_audit.event_handlers)
    new_urls = set(payload_audit.js_urls) - set(baseline_audit.js_urls)
    assert not new_elements, f"{label} introduced elements {new_elements} from {payload!r}"
    assert not new_handlers, f"{label} introduced handlers {new_handlers} from {payload!r}"
    assert not new_urls, f"{label} introduced javascript: urls {new_urls} from {payload!r}"


def _poisoned_bundle(payload: str) -> dict:
    return {
        "requirements": {
            "client_name": payload,
            "business_type": payload,
            "pain_points": [payload],
            "current_tools": [payload],
        },
        "architecture": {
            "system_name": payload,
            "tech_stack": [payload],
            "api_integrations": [payload],
            "implementation_phases": [payload],
        },
        "build_plan": {
            "recommended_builds": [
                {"name": payload, "what_it_is": payload, "why_now": payload}
            ],
            "build_order_rationale": payload,
            "start_here": payload,
        },
        "pricing": {
            "items": [{
                "name": payload,
                "tier": payload,
                "price_display": payload,
                "recurring": {"display": payload},
            }],
            "total": {
                "price_display": payload,
                "recurring_display": payload,
                "item_count": 1,
            },
        },
    }


@pytest.mark.parametrize("payload", XSS_PAYLOADS)
def test_proposal_escapes_injected_markup(payload):
    baseline = _baseline(proposal.generate_proposal)
    audit = _audit(proposal.generate_proposal(_poisoned_bundle(payload)))
    _assert_no_new_risk(audit, baseline, payload, "proposal")


@pytest.mark.parametrize("payload", XSS_PAYLOADS)
def test_welcome_packet_escapes_injected_markup(payload):
    baseline = _baseline(welcome_packet.generate_welcome_packet)
    audit = _audit(welcome_packet.generate_welcome_packet(_poisoned_bundle(payload)))
    _assert_no_new_risk(audit, baseline, payload, "welcome packet")


def test_auditor_would_catch_an_unescaped_document():
    """Guard the guard: confirm the auditor fails on genuinely unsafe HTML."""
    audit = _audit("<p><img src=x onerror=alert(1)></p>")
    assert audit.script_elements and audit.event_handlers


def test_esc_handles_quotes_and_none():
    assert esc(None) == ""
    assert "&quot;" in esc('"')
    assert "&lt;" in esc("<")
    assert "&amp;" in esc("&")


# --------------------------------------------------------------------------
# Project id handling
# --------------------------------------------------------------------------

@pytest.mark.parametrize("bad_id", [
    "../secrets",
    "a/b/c",
    "..",
    "",
    "/etc",
    "client/../../..",
])
def test_resolve_run_dir_rejects_malformed_ids(bad_id):
    from fastapi import HTTPException
    from main import resolve_run_dir
    with pytest.raises(HTTPException):
        resolve_run_dir(bad_id)


def test_resolve_run_dir_accepts_normal_id():
    from main import resolve_run_dir, CLIENTS_DIR
    path = resolve_run_dir("acme/20260101_120000")
    assert CLIENTS_DIR.resolve() in path.parents


# --------------------------------------------------------------------------
# Prompt injection posture
# --------------------------------------------------------------------------

def test_transcript_is_delimited_and_system_prompt_is_attached():
    source = (Path(__file__).resolve().parents[1] / "src" / "main.py").read_text(encoding="utf-8")
    assert "<untrusted_content>" in source
    # every model call carries the guard prompt
    assert source.count("system=ANALYSIS_SYSTEM_PROMPT") == source.count("messages.create(")


def test_server_does_not_bind_all_interfaces_by_default():
    source = (Path(__file__).resolve().parents[1] / "src" / "main.py").read_text(encoding="utf-8")
    assert '"0.0.0.0"' not in source
    assert 'SIGNALFLOW_HOST", "127.0.0.1"' in source
