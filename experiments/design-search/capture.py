import functools
import json
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from playwright.sync_api import Page, Route, sync_playwright

STATIONS = {
    "North Jetty",
    "East Breakwater",
    "Lighthouse Point",
    "Outer Buoy",
    "Ferry Basin",
    "South Pier",
}
ALERTS = {"North Jetty", "Outer Buoy"}


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        pass


def state(page: Page) -> set[str | None]:
    return {
        item.get_attribute("data-station")
        for item in page.get_by_test_id("station").all()
        if item.is_visible()
    }


def snap(page: Page, folder: Path, name: str) -> None:
    page.screenshot(path=folder / f"{name}.png", animations="disabled")


def preflight(chromium: str | None = None) -> None:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=chromium)
        try:
            page = browser.new_page()
            page.set_content("<h1>Design search preflight</h1>")
            if not page.screenshot().startswith(b"\x89PNG\r\n\x1a\n"):
                raise RuntimeError("Chromium could not render a PNG.")
        finally:
            browser.close()


def capture(product: Path, folder: Path, chromium: str | None = None) -> dict[str, Any]:
    folder.mkdir(parents=True, exist_ok=False)
    checks: dict[str, bool] = {}
    errors: list[str] = []
    try:
        handler = functools.partial(QuietHandler, directory=str(product.resolve()))
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            server.daemon_threads = True
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            url = f"http://127.0.0.1:{server.server_port}/"
            try:
                with sync_playwright() as playwright:
                    browser = playwright.chromium.launch(executable_path=chromium)
                    context = browser.new_context(
                        viewport={"width": 1440, "height": 900},
                        service_workers="block",
                        accept_downloads=False,
                    )

                    def offline(route: Route) -> None:
                        if route.request.url.startswith(url):
                            route.continue_()
                        else:
                            errors.append("Non-local resource request blocked.")
                            route.abort()

                    context.route("**/*", offline)
                    page = context.new_page()
                    page.set_default_timeout(5000)
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    page.goto(url, wait_until="load", timeout=15000)
                    page.get_by_test_id("station").first.wait_for()
                    page.evaluate("document.fonts.ready")
                    checks["all_stations"] = state(page) == STATIONS
                    checks["initial_count"] = (
                        page.get_by_test_id("alert-count").inner_text().strip() == "2"
                    )
                    checks["desktop_width"] = page.evaluate(
                        "document.documentElement.scrollWidth <= innerWidth"
                    )
                    snap(page, folder, "desktop")
                    page.get_by_test_id("filter-alert").focus()
                    page.keyboard.press("Enter")
                    checks["keyboard_filter"] = state(page) == ALERTS
                    snap(page, folder, "alerts")
                    page.locator(
                        '[data-testid="station"][data-station="North Jetty"]'
                    ).click()
                    detail = page.get_by_test_id("station-detail")
                    details = detail.inner_text().lower()
                    checks["detail_visible"] = detail.is_visible() and all(
                        value in details for value in ("north jetty", "alert", "2.8")
                    )
                    checks["trend_visible"] = page.get_by_test_id("trend").is_visible()
                    detail.scroll_into_view_if_needed()
                    snap(page, folder, "detail")
                    page.get_by_test_id("acknowledge").click()
                    checks["acknowledged_count"] = (
                        page.get_by_test_id("alert-count").inner_text().strip() == "1"
                    )
                    checks["acknowledged_filter"] = state(page) == {"Outer Buoy"}
                    page.get_by_test_id("filter-all").click()
                    checks["all_after_acknowledgment"] = state(page) == STATIONS
                    page.reload(wait_until="load", timeout=15000)
                    checks["persistent_count"] = (
                        page.get_by_test_id("alert-count").inner_text().strip() == "1"
                    )
                    page.get_by_test_id("filter-all").click()
                    page.locator(
                        '[data-testid="station"][data-station="North Jetty"]'
                    ).click()
                    checks["persistent_status"] = (
                        "acknowledged"
                        in page.get_by_test_id("station-detail").inner_text().lower()
                    )
                    snap(page, folder, "acknowledged")
                    page.set_viewport_size({"width": 390, "height": 844})
                    checks["mobile_width"] = page.evaluate(
                        "document.documentElement.scrollWidth <= innerWidth"
                    )
                    page.evaluate("window.scrollTo(0, 0)")
                    snap(page, folder, "mobile")
                    page.get_by_test_id("filter-alert").click()
                    checks["mobile_filter"] = state(page) == {"Outer Buoy"}
                    browser.close()
            finally:
                server.shutdown()
                worker.join()
    except Exception as exc:
        errors.append(f"{type(exc).__name__}: {exc}")
    report = {
        "passed": len(checks) == 13 and all(checks.values()) and not errors,
        "checks": checks,
        "errors": errors,
    }
    (folder / "observations.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    return report
