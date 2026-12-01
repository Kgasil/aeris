"""Verify the unpublished institutional preview on a loopback HTTP server."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sys
from threading import Thread

from playwright.sync_api import expect, sync_playwright


ISSUE_URL = "https://github.com/Kgasil/aeris/issues/new"
VIEWPORTS = (
    ("desktop", 1440, 900, False),
    ("tablet", 768, 1024, False),
    ("mobile", 320, 780, True),
)
HEADINGS = {
    "pt-BR": "Um jeito mais leve de trabalhar.",
    "en": "A lighter way to work.",
    "es": "Una forma más ligera de trabajar.",
}


def verify_layout(page, width):
    geometry = page.evaluate(
        """() => {
            const root = document.documentElement;
            const title = document.querySelector('h1').getBoundingClientRect();
            return {
                width: window.innerWidth,
                documentWidth: root.scrollWidth,
                titleLeft: title.left,
                titleRight: title.right,
            };
        }"""
    )
    assert geometry["width"] == width, geometry
    assert geometry["documentWidth"] <= width, geometry
    assert 0 <= geometry["titleLeft"] < geometry["titleRight"] <= width, geometry


def verify_keyboard(page):
    skip = page.get_by_role("link", name="Ir para o conteúdo")
    page.keyboard.press("Tab")
    expect(skip).to_be_focused()
    expect(skip).to_be_in_viewport(ratio=1)
    expect(skip).to_have_css("outline-style", "solid")
    expect(skip).to_have_css("outline-width", "3px")
    page.keyboard.press("Enter")
    expect(page.get_by_role("main")).to_be_focused()
    assert page.url.endswith("#principal"), page.url


def verify_forced_colors(page):
    area = page.get_by_role("combobox", name="Area", exact=True)
    expect(area).to_have_css("appearance", "none")
    page.emulate_media(forced_colors="active")
    try:
        expect(area).to_have_css("appearance", "auto")
        for selector in ('.language button[aria-pressed="true"]', '.ecosystem a[aria-current="page"]'):
            expect(page.locator(selector)).to_have_css("text-decoration-line", "underline")
        area.focus()
        area.press("End")
        expect(area).to_have_value("site")
        area.press("Home")
        expect(area).to_have_value("desktop")
    finally:
        page.emulate_media(forced_colors="none")
    print("Forced colors: native area selector, keyboard changes and visible selected states.")


def audit_accessibility(page, path):
    results = page.evaluate("""async () => {
        const report = await axe.run({
            runOnly: {type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]}
        });
        const findings = rules => rules.map(rule => ({
            id: rule.id, help: rule.helpUrl, targets: rule.nodes.map(node => node.target),
        }));
        return {
            engine: report.testEngine, passedRules: report.passes.map(rule => rule.id),
            violations: findings(report.violations), needsReview: findings(report.incomplete),
        };
    }""")
    path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"{path.stem}: {len(results['passedRules'])} rules passed, "
          f"{len(results['violations'])} violations, {len(results['needsReview'])} rules need review.", flush=True)
    assert results["passedRules"], f"No applicable accessibility rules in {path.name}"
    assert not results["violations"], f"{path.name}: {results['violations']}"


def verify_feedback(page, context, origin, local_requests, external_requests, audit_path):
    context.grant_permissions(["clipboard-read", "clipboard-write"], origin=origin)
    clipboard_before = page.evaluate("navigator.clipboard.readText()")
    request_count = len(local_requests)
    page.locator("#area").select_option("site")
    message = page.locator("#message")
    preview = page.locator("#preview")
    review = page.get_by_role("button", name="Review report")
    status = page.get_by_role("status")
    draft = "<strong>Fictional report</strong>\nDetails for the preview."

    expect(status).to_be_empty()
    expect(status).to_have_attribute("aria-atomic", "true")
    message.fill("   ")
    review.press("Enter")
    expect(status).to_have_text(
        "Describe what happened before reviewing your report."
    )
    expect(message).to_be_focused()
    expect(preview).to_be_hidden()

    message.fill(draft)
    review.press("Enter")
    expect(page.locator("#preview-title")).to_be_focused()
    rendered = page.get_by_role("region", name="Report preview", exact=True)
    page.keyboard.press("Tab")
    expect(rendered).to_be_focused()
    expected_report = f"Area: Institutional website\n\n{draft}"
    assert rendered.text_content() == expected_report
    expect(rendered.locator("strong")).to_have_count(0)
    assert page.evaluate("navigator.clipboard.readText()") == clipboard_before
    audit_accessibility(page, audit_path)

    page.get_by_role("button", name="Copy text").click()
    expect(status).to_have_text("Text copied.")
    assert page.evaluate("navigator.clipboard.readText()") == expected_report
    new_requests = local_requests[request_count:]
    assert all(url == f"{origin}/assets/aeris-symbol.svg" for url in new_requests), new_requests
    assert not external_requests, external_requests

    issue = page.get_by_role("link", name="Open public issue in a new tab")
    with context.expect_page() as new_tab:
        issue.click()
    popup = new_tab.value
    popup.wait_for_load_state()
    assert popup.url == ISSUE_URL, popup.url
    assert popup.evaluate("window.opener === null")
    popup.close()
    assert external_requests == [("GET", ISSUE_URL, None, None)], external_requests

    message.fill("Revised fictional report")
    expect(preview).to_be_hidden()
    expect(page.locator("#preview-text")).to_be_empty()
    expect(status).to_be_empty()
    assert page.evaluate("localStorage.length + sessionStorage.length") == 0
    assert not context.cookies()
    print("Feedback: literal and editable preview, explicit clipboard copy, "
          "public issue address without draft or referrer, no background requests.")


def verify_preview(browser, origin, evidence, axe_source):
    for label, width, height, mobile in VIEWPORTS:
        context = browser.new_context(
            viewport={"width": width, "height": height},
            is_mobile=mobile,
            has_touch=mobile,
            service_workers="block",
        )
        local_requests = []
        external_requests = []
        errors = []

        def capture_request(route):
            request = route.request
            if request.url.startswith(origin + "/"):
                local_requests.append(request.url)
                route.continue_()
            else:
                external_requests.append(
                    (request.method, request.url, request.post_data, request.header_value("referer"))
                )
                # Keep the issue link functional in the test without connecting to GitHub.
                if request.url == ISSUE_URL:
                    route.fulfill(status=200, content_type="text/plain", body="Issue URL verified")
                else:
                    route.abort()

        try:
            context.route("**/*", capture_request)
            page = context.new_page()
            page.on("pageerror", lambda error: errors.append(str(error)))
            response = page.goto(origin)
            assert response is not None and response.ok
            expect(page.locator(".wordmark img")).to_have_js_property("complete", True)
            assert page.locator(".wordmark img").evaluate("(image) => image.naturalWidth > 0")
            if label != "tablet":
                page.screenshot(path=evidence / f"{label}-pt-BR.png", full_page=True)

            verify_keyboard(page)
            page.evaluate(axe_source)
            for lang, title in HEADINGS.items():
                selector = page.locator(f'[data-language="{lang}"]')
                selector.click()
                expect(selector).to_have_attribute("aria-pressed", "true")
                expect(page.locator(".language [aria-pressed=true]")).to_have_count(1)
                expect(page.locator("html")).to_have_attribute("lang", lang)
                expect(page.get_by_role("heading", level=1)).to_have_text(title)
                verify_layout(page, width)
                print(f"{label} ({width}x{height}), {lang}: rendered within width.")
                audit_accessibility(page, evidence / f"axe-{label}-{lang}.json")
            page.goto(f"{origin}/index.html?lang=en#aeris-ai-setup")
            page.reload()
            expect(page.locator("html")).to_have_attribute("lang", "en")
            expect(page.locator("#aeris-ai-setup h2")).to_be_in_viewport()
            assert not external_requests, external_requests
            if label == "desktop":
                verify_forced_colors(page)
                page.evaluate(axe_source)
                verify_feedback(page, context, origin, local_requests, external_requests,
                                evidence / "axe-desktop-en-feedback.json")
            assert not errors, errors
        finally:
            context.close()


def main(evidence, axe_path):
    evidence.mkdir(parents=True, exist_ok=True)
    axe_source = axe_path.read_text(encoding="utf-8")
    source = Path(__file__).resolve().with_name("institutional")
    handler = partial(SimpleHTTPRequestHandler, directory=source)
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        server_thread = Thread(target=server.serve_forever, daemon=True)
        server_thread.start()
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch()
                try:
                    print(f"Chromium {browser.version}")
                    verify_preview(browser, f"http://127.0.0.1:{server.server_port}", evidence, axe_source)
                finally:
                    browser.close()
        finally:
            server.shutdown()
            server_thread.join()


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
