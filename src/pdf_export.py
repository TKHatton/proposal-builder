"""
Server-side HTML -> PDF rendering for client-facing documents.

Renders through headless Chromium (Playwright) so a PDF file exists as soon
as the request completes, instead of depending on someone opening the
document in a browser and manually running File -> Print -> Save as PDF.
"""

from playwright.sync_api import sync_playwright

# Chromium's header/footer templates render in their own sandboxed iframe -
# the document's own stylesheet doesn't reach them, so this needs plain
# inline styles rather than the shared brand CSS variables.
FOOTER_NAME = "Lenise Kenney &middot; Digital Jaywalking Academy"


def render_html_to_pdf(html: str, footer: bool = True) -> bytes:
    """Render a self-contained HTML document to PDF bytes.

    Runs synchronously (Playwright's sync API) - callers on an async route
    should offload this to a thread, since launching and driving a browser
    blocks for a couple seconds.

    footer=True prints a name/page-number line on every page, so the
    document still identifies itself and keeps its place if a client
    prints a physical copy.
    """
    footer_template = (
        f'<div style="width:100%; font-family: Arial, sans-serif; font-size:9px; '
        f'color:#6B6862; padding:0 0.4in; display:flex; justify-content:space-between;">'
        f'<span>{FOOTER_NAME}</span>'
        f'<span><span class="pageNumber"></span>/<span class="totalPages"></span></span>'
        f'</div>'
    )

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
                display_header_footer=footer,
                header_template="<span></span>",
                footer_template=footer_template if footer else "<span></span>",
                margin={
                    "top": "0.4in",
                    "bottom": "0.65in" if footer else "0.4in",
                    "left": "0.4in",
                    "right": "0.4in",
                },
            )
        finally:
            browser.close()
    return pdf_bytes
