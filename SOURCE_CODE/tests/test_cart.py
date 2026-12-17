from decimal import Decimal

import pytest

from utilities.helpers import BACKPACK, BIKE_LIGHT, BOLT_SHIRT

pytestmark = pytest.mark.regression


@pytest.mark.tc("TC-CART-001")
@pytest.mark.smoke
def test_open_cart(logged_in, cart, actual):
    logged_in.open_cart()
    assert cart.url_contains("cart.html")
    assert cart.is_visible(cart.CHECKOUT)
    actual("cart.html opened with Checkout button")


@pytest.mark.tc("TC-CART-002")
def test_selected_product(cart_with_item, actual):
    names = cart_with_item.texts(cart_with_item.NAMES)
    quantities = cart_with_item.texts(cart_with_item.QUANTITIES)
    actual(f"Items: {names}; quantities: {quantities}")
    assert names == [BACKPACK]
    assert quantities == ["1"]


@pytest.mark.tc("TC-CART-003")
def test_product_price(cart_with_item, actual):
    price = Decimal(cart_with_item.text(cart_with_item.PRICES).replace("$", ""))
    actual(f"Price shown: ${price}")
    assert price == Decimal("29.99")


@pytest.mark.tc("TC-CART-004")
def test_remove_product(logged_in, cart, actual):
    logged_in.add(BACKPACK, BIKE_LIGHT)
    logged_in.open_cart()
    logged_in.remove(BACKPACK)
    cart.wait.until(lambda d: cart.count(cart.ITEMS) == 1)
    actual(f"Items left: {cart.names()}")
    assert cart.names() == [BIKE_LIGHT]


@pytest.mark.tc("TC-CART-005")
def test_remove_all(logged_in, cart, actual):
    logged_in.add(BACKPACK, BIKE_LIGHT, BOLT_SHIRT)
    logged_in.open_cart()
    cart.remove_all()
    actual(f"Items: {cart.count(cart.ITEMS)}; badge: {logged_in.badge_count()}")
    assert cart.count(cart.ITEMS) == 0
    assert logged_in.badge_count() == 0


@pytest.mark.tc("TC-CART-006")
def test_continue_shopping(cart_with_item, inventory, actual):
    cart_with_item.continue_shopping()
    assert inventory.is_loaded()
    actual("Returned to inventory.html")


@pytest.mark.tc("TC-CART-007")
@pytest.mark.smoke
def test_proceed_to_checkout(cart_with_item, checkout, actual):
    cart_with_item.checkout()
    assert checkout.url_contains("checkout-step-one.html")
    assert checkout.is_visible(checkout.FIRST_NAME)
    actual("checkout-step-one.html opened with the information form")


@pytest.mark.tc("TC-CART-008")
def test_cart_persists(cart_with_item, inventory, actual):
    driver = cart_with_item.driver
    driver.refresh()
    cart_with_item.continue_shopping()
    assert inventory.is_loaded()
    driver.back()
    assert cart_with_item.url_contains("cart.html")
    names = cart_with_item.texts(cart_with_item.NAMES)
    actual(f"Items after refresh and Back: {names}")
    assert names == [BACKPACK]
