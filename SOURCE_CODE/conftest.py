"""Shared fixtures and Pytest hooks."""
import json
import platform
from datetime import datetime

import pytest
from selenium import webdriver
from selenium.common.exceptions import WebDriverException

from config import config
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from pages.overview_page import OverviewPage
from utilities.helpers import BACKPACK, BIKE_LIGHT, REPORT_DIR, SCREENSHOT_DIR, screenshot_path
from utilities.test_catalog import CATALOG

RESULTS = {}
ENVIRONMENT = {}


def pytest_addoption(parser):
    parser.addoption("--browser-name", default=config.BROWSER, choices=["chrome", "firefox"])
    parser.addoption("--headless", action="store_true", help="run without a visible window")
    parser.addoption("--sut-url", default=config.BASE_URL, help="application under test")
    parser.addoption("--no-docs", action="store_true", help="skip rebuilding Word/Excel/PowerPoint documents")


# ---------- browser setup and teardown ----------
def _create_browser(name, headless):
    if name == "firefox":
        options = webdriver.FirefoxOptions()
        if headless:
            options.add_argument("-headless")
        return webdriver.Firefox(options=options)
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--window-size=1366,900")
    if headless:
        options.add_argument("--headless=new")
    # Stop Chrome's "change your password" popup from blocking clicks
    options.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    })
    return webdriver.Chrome(options=options)


@pytest.fixture
def base_url_sut(request):
    return request.config.getoption("--sut-url")


@pytest.fixture
def driver(request):
    """A fresh browser per test, so no test depends on another."""
    browser = _create_browser(request.config.getoption("--browser-name"),
                              request.config.getoption("--headless"))
    request.node.user_properties.append(
        ("browser", f"{browser.capabilities['browserName']} {browser.capabilities['browserVersion']}"))
    yield browser
    browser.quit()


# ---------- page objects ----------
@pytest.fixture
def login_page(driver, base_url_sut):
    page = LoginPage(driver, base_url_sut)
    page.open()
    return page


@pytest.fixture
def inventory(driver, base_url_sut):
    return InventoryPage(driver, base_url_sut)


@pytest.fixture
def cart(driver, base_url_sut):
    return CartPage(driver, base_url_sut)


@pytest.fixture
def checkout(driver, base_url_sut):
    return CheckoutPage(driver, base_url_sut)


@pytest.fixture
def overview(driver, base_url_sut):
    return OverviewPage(driver, base_url_sut)


# ---------- application states ----------
@pytest.fixture
def login_as(login_page, inventory):
    def _login(username=config.USERNAME):
        login_page.login(username, config.PASSWORD)
        assert inventory.is_loaded(), f"{username} could not reach the inventory page"
        return inventory
    return _login


@pytest.fixture
def logged_in(login_as):
    return login_as()


@pytest.fixture
def cart_with_item(logged_in, cart):
    logged_in.add(BACKPACK)
    logged_in.open_cart()
    return cart


@pytest.fixture
def at_checkout(cart_with_item, checkout):
    cart_with_item.checkout()
    return checkout


@pytest.fixture
def at_overview(logged_in, cart, checkout, overview):
    logged_in.add(BACKPACK, BIKE_LIGHT)
    logged_in.open_cart()
    cart.checkout()
    checkout.fill("Juan", "Dela Cruz", "6000")
    checkout.submit()
    return overview


@pytest.fixture
def actual(request):
    """Tests call actual("...") to record what the application really did."""
    def _record(message):
        request.node.user_properties.append(("actual", str(message)))
    return _record


# ---------- reporting hooks ----------
def pytest_collection_finish(session):
    """A full run replaces old screenshots, so the folder always matches the latest report."""
    config_ = session.config
    if hasattr(config_, "workerinput") or config_.option.collectonly:
        return
    if len([i for i in session.items if i.get_closest_marker("tc")]) >= len(CATALOG):
        for old in SCREENSHOT_DIR.glob("*.png"):
            old.unlink()



def pytest_collection_modifyitems(items):
    for item in items:
        marker = item.get_closest_marker("tc")
        if marker:
            item.user_properties.append(("tc", marker.args[0]))


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Screenshot every executed test (PASS_ or FAIL_ prefix) while the browser is still open."""
    outcome = yield
    report = outcome.get_result()
    driver = item.funcargs.get("driver")
    ran = report.when == "call" or (report.when == "setup" and report.failed)
    if not (ran and driver) or report.skipped:
        return
    status = "FAIL" if report.failed else "PASS"
    marker = item.get_closest_marker("tc")
    worker = getattr(item.config, "workerinput", {}).get("workerid", "main")
    path = screenshot_path(marker.args[0] if marker else item.name, worker, status)
    try:
        driver.save_screenshot(str(path))
    except WebDriverException as error:      # e.g. an alert is still open
        print(f"Screenshot could not be taken: {error.msg}")
        return
    report.user_properties.append(("screenshot", path.name))
    html = item.config.pluginmanager.getplugin("html")
    if html:
        extras = getattr(report, "extras", [])
        extras.append(html.extras.png(driver.get_screenshot_as_base64()))
        report.extras = extras


def pytest_runtest_logreport(report):
    """Runs in the main process, so it also collects results from xdist workers."""
    props = dict(report.user_properties)
    tc = props.get("tc")
    if not tc or report.outcome == "rerun":
        return
    entry = RESULTS.setdefault(tc, {"status": "PASS", "duration": 0.0, "actual": "",
                                    "error": "", "screenshot": ""})
    entry["duration"] = round(entry["duration"] + report.duration, 2)
    entry["actual"] = props.get("actual", entry["actual"])
    entry["screenshot"] = props.get("screenshot", entry["screenshot"])
    if "browser" in props:
        ENVIRONMENT["browser"] = props["browser"]
    if report.failed:
        entry["status"] = "FAIL"
        crash = getattr(report.longrepr, "reprcrash", None)
        entry["error"] = (crash.message if crash else str(report.longrepr))[:300]
    elif report.skipped:
        entry["status"] = "SKIPPED"


def pytest_sessionfinish(session):
    if hasattr(session.config, "workerinput") or not RESULTS:
        return
    REPORT_DIR.mkdir(exist_ok=True)
    data = {
        "executed_at": datetime.now().strftime("%B %d, %Y %I:%M %p"),
        "url": session.config.getoption("--sut-url"),
        "browser": ENVIRONMENT.get("browser", session.config.getoption("--browser-name")),
        "os": f"{platform.system()} {platform.release()}",
        "python": platform.python_version(),
        "results": {k: RESULTS[k] for k in CATALOG if k in RESULTS},
    }
    browser = session.config.getoption("--browser-name")
    for name in ("results.json", f"results_{browser}.json"):
        (REPORT_DIR / name).write_text(json.dumps(data, indent=2), encoding="utf-8")


def pytest_html_report_title(report):
    report.title = f"SauceDemo Automated Test Report - {config.STUDENT_NAME}"


@pytest.hookimpl(trylast=True)
def pytest_unconfigure(config):
    """After the HTML report is written, rebuild the documents (full runs only)."""
    if hasattr(config, "workerinput") or config.getoption("--no-docs", default=False):
        return
    if len(RESULTS) < len(CATALOG):          # partial run: leave the documents alone
        return
    try:
        from utilities.generate_reports import main as build_documents
        build_documents()
    except (Exception, SystemExit) as error:    # never turn a good test run into a failure
        print(f"Documents were not rebuilt: {error}")
