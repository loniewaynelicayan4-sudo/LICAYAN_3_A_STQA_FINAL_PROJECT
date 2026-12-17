"""Checkout Information (TC-CHK) and Checkout Overview (TC-OVR)."""
from decimal import Decimal

import pytest

from config import config
from utilities.helpers import BACKPACK, BIKE_LIGHT, expected_tax

pytestmark = pytest.mark.regression


@pytest.mark.tc("TC-CHK-001")
@pytest.mark.smoke
def test_valid_information(at_checkout, actual):
    at_checkout.fill("Juan", "Dela Cruz", "6000")
    at_checkout.submit()
    assert at_checkout.url_contains("checkout-step-two.html")
    actual("Proceeded to checkout-step-two.html")


@pytest.mark.negative
@pytest.mark.parametrize("first,last,postal,expected", [
    pytest.param(f, l, p, e, id=tc, marks=pytest.mark.tc(tc)) for tc, f, l, p, e in [
        ("TC-CHK-002", "", "Dela Cruz", "6000", "First Name is required"),
        ("TC-CHK-003", "Juan", "", "6000", "Last Name is required"),
        ("TC-CHK-004", "Juan", "Dela Cruz", "", "Postal Code is required"),
        ("TC-CHK-005", "", "", "", "First Name is required")]
])
def test_required_fields(at_checkout, actual, first, last, postal, expected):
    at_checkout.fill(first, last, postal)
    at_checkout.submit()
    message = at_checkout.error_message()
    actual(f"Error shown: {message}")
    assert expected in message


@pytest.mark.tc("TC-CHK-006")
def test_numeric_postal_code(at_checkout, actual):
    at_checkout.fill("Juan", "Dela Cruz", "0000000000")
    assert at_checkout.value(at_checkout.POSTAL_CODE) == "0000000000"
    at_checkout.submit()
    assert at_checkout.url_contains("checkout-step-two.html")
    actual("10-digit numeric postal code accepted")


@pytest.mark.tc("TC-CHK-007")
def test_cancel_information(at_checkout, cart, actual):
    at_checkout.cancel()
    assert cart.url_contains("cart.html")
    names = cart.texts(cart.NAMES)
    actual(f"Returned to cart with {names}")
    assert names == [BACKPACK]


@pytest.mark.tc("TC-CHK-008")
@pytest.mark.negative
def test_whitespace_only(at_checkout, actual):
    at_checkout.fill("   ", "   ", "   ")
    at_checkout.submit()
    # wait until the form either shows an error or moves to the overview
    at_checkout.wait.until(lambda d: "step-two" in d.current_url
                           or d.find_elements(*at_checkout.ERROR))
    advanced = "step-two" in at_checkout.driver.current_url
    actual("Blank spaces were accepted; overview page opened" if advanced
           else "Validation error shown")
    assert not advanced, "Whitespace-only information was accepted"


@pytest.mark.tc("TC-CHK-009")
def test_problem_user_last_name(login_as, cart, checkout, actual):
    page = login_as(config.PROBLEM_USER)
    page.add(BACKPACK)
    page.open_cart()
    cart.checkout()
    checkout.fill("Juan", "Dela Cruz", "6000")
    first, last = checkout.value(checkout.FIRST_NAME), checkout.value(checkout.LAST_NAME)
    actual(f"First Name field: '{first}'; Last Name field: '{last}'")
    assert (first, last) == ("Juan", "Dela Cruz"), "Typing a last name changes the first name"


@pytest.mark.tc("TC-OVR-001")
def test_overview_items(at_overview, actual):
    names = at_overview.names()
    actual(f"Items listed: {names}")
    assert names == [BACKPACK, BIKE_LIGHT]


@pytest.mark.tc("TC-OVR-002")
def test_item_total(at_overview, actual):
    shown = at_overview.amount(at_overview.SUBTOTAL)
    actual(f"Item total: ${shown}")
    assert shown == sum(at_overview.item_prices()) == Decimal("39.98")


@pytest.mark.tc("TC-OVR-003")
def test_tax(at_overview, actual):
    tax = at_overview.amount(at_overview.TAX)
    actual(f"Tax: ${tax}")
    assert tax == expected_tax(at_overview.amount(at_overview.SUBTOTAL))


@pytest.mark.tc("TC-OVR-004")
def test_final_total(at_overview, actual):
    subtotal, tax, total = (at_overview.amount(x) for x in
                            (at_overview.SUBTOTAL, at_overview.TAX, at_overview.TOTAL))
    actual(f"{subtotal} + {tax} = {total}")
    assert total == subtotal + tax


@pytest.mark.tc("TC-OVR-005")
def test_cancel_overview(at_overview, inventory, actual):
    at_overview.cancel()
    assert inventory.is_loaded()
    actual("Returned to inventory.html")


@pytest.mark.tc("TC-OVR-006")
@pytest.mark.smoke
def test_finish(at_overview, actual):
    at_overview.finish()
    assert at_overview.url_contains("checkout-complete.html")
    actual("checkout-complete.html opened")


@pytest.mark.tc("TC-OVR-007")
@pytest.mark.negative
def test_empty_cart_checkout_blocked(logged_in, cart, actual):
    logged_in.open_cart()
    assert cart.count(cart.ITEMS) == 0
    cart.checkout()
    advanced = "checkout-step-one" in cart.driver.current_url
    actual("Checkout page opened with an empty cart" if advanced else "User stayed on the cart")
    assert not advanced, "Checkout is allowed with an empty cart"
