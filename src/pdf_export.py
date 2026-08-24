"""
Server-side HTML -> PDF rendering for client-facing documents.

Renders through headless Chromium (Playwright) so a PDF file exists as soon
as the request completes, instead of depending on someone opening the
document in a browser and manually running File -> Print -> Save as PDF.
"""

from playwright.sync_api import sync_playwright


def render_html_to_pdf(html: str) -> bytes:
    """Render a self-contained HTML document to PDF bytes.

    Runs synchronously (Playwright's sync API) - callers on an async route
    should offload this to a thread, since launching and driving a browser
    blocks for a couple seconds.
    """
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            page = browser.new_page()
            page.set_content(html, wait_until="networkidle")
            # Hide the on-screen toolbar (Download PDF / Draft email buttons)
            # so they don't show up in the printed document itself.
            page.add_style_tag(content=".no-print { display: none !important; }")
            pdf_bytes = page.pdf(
                format="Letter",
                print_background=True,
                margin={"top": "0.4in", "bottom": "0.4in", "left": "0.4in", "right": "0.4in"},
            )
        finally:
            browser.close()
    return pdf_bytes
