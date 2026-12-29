"""
End-to-end tests in the browser (Playwright).

Optional: they do not run with a plain ``pytest``. To run them:

    pip install playwright
    playwright install chromium
    pytest -m e2e

To use a browser that is already installed (e.g. Edge), set
``E2E_BROWSER_CHANNEL=msedge``.
"""

import os
import threading

import pytest
from werkzeug.serving import make_server

from tests.conftest import EXAMPLE_CSV

sync_api = pytest.importorskip("playwright.sync_api")

pytestmark = pytest.mark.e2e

DYNAMIC_URL = "/graph/rl-dynamic-thickness?slider_min=1&slider_max=5"


@pytest.fixture(scope="module")
def base_url(tmp_path_factory):
    """Starts the real application (with CSRF) on a free port."""
    from src.app import create_app

    previous = os.environ.get("DATA_FOLDER_PATH")
    os.environ["DATA_FOLDER_PATH"] = str(tmp_path_factory.mktemp("data"))
    app = create_app({"SECRET_KEY": "e2e"})
    server = make_server("127.0.0.1", 0, app, threaded=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
    if previous is None:
        os.environ.pop("DATA_FOLDER_PATH", None)
    else:
        os.environ["DATA_FOLDER_PATH"] = previous


@pytest.fixture(scope="module")
def browser():
    with sync_api.sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch(
                channel=os.getenv("E2E_BROWSER_CHANNEL") or None
            )
        except sync_api.Error as error:
            pytest.skip(f"Browser unavailable for Playwright: {error}")
        yield browser
        browser.close()


@pytest.fixture
def page(browser, base_url):
    """Page with the example file already uploaded, collecting errors."""
    context = browser.new_context(viewport={"width": 1366, "height": 768})
    page = context.new_page()
    page.errors = []
    page.on("pageerror", lambda error: page.errors.append(str(error)))
    page.on(
        "console",
        lambda msg: msg.type == "error" and page.errors.append(msg.text),
    )
    page.goto(base_url + "/upload")
    page.set_input_files("input[type=file]", EXAMPLE_CSV)
    page.click("input[type=submit]")
    page.wait_for_url("**/information")
    yield page
    context.close()


def test_slider_updates_graph_without_reloading(page, base_url):
    page.goto(base_url + DYNAMIC_URL)
    assert page.is_hidden("#update-button")
    page.evaluate("window.notReloaded = true")

    with page.expect_response(lambda r: "/image" in r.url) as response:
        page.eval_on_selector(
            "#thickness",
            """s => { s.value = '3.5';
                s.dispatchEvent(new Event('input', {bubbles: true}));
                s.dispatchEvent(new Event('change', {bubbles: true})); }""",
        )
    assert response.value.status == 200
    assert page.evaluate("window.notReloaded === true")
    # The site opens in English
    assert page.inner_text("#thickness-text") == "Thickness: 3.5 mm"
    assert "thickness=3.5" in page.get_attribute("#download-link", "href")
    assert "thickness=3.5" in page.url
    assert page.errors == []


def test_invalid_range_shows_message(page, base_url):
    page.goto(base_url + DYNAMIC_URL)
    page.fill("input[name=slider_min]", "6")
    page.dispatch_event("input[name=slider_min]", "change")
    assert page.is_visible("#graph-message")
    assert "smaller" in page.inner_text("#graph-message")


def test_language_switch_keeps_the_chosen_thickness(page, base_url):
    page.goto(base_url + DYNAMIC_URL)
    assert page.get_attribute("html", "lang") == "en"
    with page.expect_response(lambda r: "/image" in r.url):
        page.eval_on_selector(
            "#thickness",
            """s => { s.value = '2.5';
                s.dispatchEvent(new Event('input', {bubbles: true}));
                s.dispatchEvent(new Event('change', {bubbles: true})); }""",
        )
    page.click("a.language-option[data-lang='pt']")
    page.wait_for_load_state("networkidle")
    assert page.get_attribute("html", "lang") == "pt-BR"
    assert page.inner_text("#thickness-text") == "Espessura: 2.5 mm"
    # The choice is saved: the next page also opens in Portuguese
    page.goto(base_url + "/about")
    assert page.inner_text("h1") == "Sobre o projeto"
    assert page.errors == []


@pytest.mark.parametrize(
    "path",
    [
        "/graph/mu-epsilon",
        "/graph/rl-fixed-thickness",
        "/graph/rl-variable-thickness?start=1&end=5&step=0.5",
        "/graph/rl-dynamic-thickness?slider_min=1&slider_max=5",
    ],
)
@pytest.mark.parametrize("width, height", [(1366, 768), (390, 844)])
def test_graphs_load_and_fit_the_screen(page, base_url, path, width, height):
    page.set_viewport_size({"width": width, "height": height})
    page.goto(base_url + path)
    page.wait_for_load_state("networkidle")
    sizes = page.evaluate(
        """() => {
            const img = document.getElementById('graph-image');
            const download = document.getElementById('download-link');
            return {
                imageWidth: img.naturalWidth,
                imageBottom: img.getBoundingClientRect().bottom,
                downloadBottom: download.getBoundingClientRect().bottom,
                contentWidth: document.documentElement.scrollWidth,
            };
        }"""
    )
    assert sizes["imageWidth"] > 0
    assert sizes["imageBottom"] <= height
    assert sizes["downloadBottom"] <= height
    assert sizes["contentWidth"] <= width
    assert page.errors == []


def test_upload_shows_the_chosen_file_name(browser, base_url):
    context = browser.new_context(locale="pt-BR")
    page = context.new_page()
    page.goto(base_url + "/upload?lang=en")
    # The translated button replaces the browser's native field
    assert page.inner_text(".file-button") == "Choose file"
    assert page.inner_text(".file-name") == "No file selected"
    page.set_input_files("input[type=file]", EXAMPLE_CSV)
    assert page.inner_text(".file-name") == "example.csv"
    page.click("input[type=submit]")
    page.wait_for_url("**/information")
    context.close()
