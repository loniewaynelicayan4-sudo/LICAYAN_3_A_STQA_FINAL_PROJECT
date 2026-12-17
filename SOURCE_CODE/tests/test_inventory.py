import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import config
from utilities.helpers import BACKPACK, BIKE_LIGHT, CATALOG_PRICES

pytestmark = pytest.mark.regression


@pytest.mark.tc("TC-PROD-001")
@pytest.mark.smoke
def test_inventory_loads(logged_in, actual):
    logged_in.driver.refresh()
    assert logged_in.is_loaded()
    actual("Inventory page with title 'Products' stayed loaded after refresh")


@pytest.mark.tc("TC-PROD-002")
def test_product_count(logged_in, actual):
    count = len(logged_in.find_all(logged_in.ITEMS))
    actual(f"{count} products displayed")
    assert count == 6


@pytest.mark.tc("TC-PROD-003")
def test_product_names(logged_in, actual):
    names = logged_in.names()
    actual(f"Names shown: {', '.join(names)}")
    assert sorted(names) == sorted(CATALOG_PRICES)


@pytest.mark.tc("TC-PROD-004")
def test_product_prices(logged_in, actual):
    shown = dict(zip(logged_in.names(), logged_in.prices()))
    actual("Prices: " + ", ".join(f"{n} ${p}" for n, p in shown.items()))
    assert shown == CATALOG_PRICES


@pytest.mark.tc("TC-PROD-005")
@pytest.mark.smoke
def test_add_one_product(logged_in, actual):
    logged_in.add(BACKPACK)
    actual(f"Cart badge: {logged_in.badge_count()}")
    assert logged_in.badge_count() == 1


@pytest.mark.tc("TC-PROD-006")
def test_add_all_products(logged_in, actual):
    logged_in.add_every_product()
    actual(f"Cart badge: {logged_in.badge_count()}")
    assert logged_in.badge_count() == 6


@pytest.mark.tc("TC-PROD-007")
def test_remove_from_inventory(logged_in, actual):
    logged_in.add(BACKPACK, BIKE_LIGHT)
    assert logged_in.badge_count() == 2
    logged_in.remove(BACKPACK)
    actual(f"Cart badge after removal: {logged_in.badge_count()}")
    assert logged_in.badge_count() == 1


@pytest.mark.parametrize("option,field,reverse", [
    pytest.param(option, field, reverse, id=tc, marks=pytest.mark.tc(tc))
    for tc, option, field, reverse in [
        ("TC-PROD-008", "az", "names", False), ("TC-PROD-009", "za", "names", True),
        ("TC-PROD-010", "lohi", "prices", False), ("TC-PROD-011", "hilo", "prices", True)]
])
def test_sorting(logged_in, actual, option, field, reverse):
    if option == "az":          # A-Z is the default, so change it first
        logged_in.sort_by("za")
    logged_in.sort_by(option)
    values = getattr(logged_in, field)()
    actual("Order shown: " + ", ".join(str(v) for v in values))
    assert values == sorted(values, reverse=reverse)


@pytest.mark.tc("TC-PROD-012")
def test_product_descriptions(logged_in, actual):
    descriptions = logged_in.texts(logged_in.DESCRIPTIONS)
    filled = [d for d in descriptions if d.strip()]
    actual(f"{len(filled)} non-empty descriptions")
    assert len(filled) == 6


@pytest.mark.tc("TC-PROD-013")
def test_problem_user_images(login_as, actual):
    page = login_as(config.PROBLEM_USER)
    unique = len(set(page.image_sources()))
    actual(f"{unique} distinct image file(s) used for 6 products")
    assert unique == 6, "Products share the same (broken) image"


@pytest.mark.tc("TC-PROD-014")
def test_visual_user_prices(login_as, actual):
    page = login_as(config.VISUAL_USER)
    shown = dict(zip(page.names(), page.prices()))
    wrong = [n for n, price in shown.items() if price != CATALOG_PRICES[n]]
    actual(f"{len(wrong)} of 6 prices differ from the catalog")
    assert not wrong, f"Incorrect prices: {wrong}"


@pytest.mark.tc("TC-PROD-015")
def test_error_user_sorting(login_as, actual):
    page = login_as(config.ERROR_USER)
    page.sort_by("za")
    try:                                   # exception handling: the alert may not exist
        alert = WebDriverWait(page.driver, 3).until(EC.alert_is_present())
        message = alert.text
        alert.accept()
    except TimeoutException:
        message = ""
    names = page.names()
    actual(f"Alert: {message}" if message else "No alert shown")
    assert not message, f"Error alert appeared: {message}"
    assert names == sorted(names, reverse=True)


@pytest.mark.tc("TC-PROD-016")
def test_error_user_add_all(login_as, actual):
    page = login_as(config.ERROR_USER)
    page.add_every_product()
    actual(f"Cart badge after 6 clicks: {page.badge_count()}")
    assert page.badge_count() == 6, f"Only {page.badge_count()} of 6 products were added"
