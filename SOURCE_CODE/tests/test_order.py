import pytest

pytestmark = pytest.mark.regression


@pytest.mark.tc("TC-ORD-001")
@pytest.mark.smoke
def test_complete_transaction(at_overview, inventory, actual):
    at_overview.finish()
    assert at_overview.url_contains("checkout-complete.html")
    assert inventory.badge_count() == 0
    actual("Confirmation page shown; cart badge cleared")


@pytest.mark.tc("TC-ORD-002")
def test_success_message(at_overview, actual):
    at_overview.finish()
    header = at_overview.text(at_overview.COMPLETE_HEADER)
    body = at_overview.text(at_overview.COMPLETE_TEXT)
    actual(f"Message: {header}")
    assert header == "Thank you for your order!"
    assert "dispatched" in body


@pytest.mark.tc("TC-ORD-003")
def test_back_home(at_overview, inventory, actual):
    at_overview.finish()
    at_overview.back_home()
    assert inventory.is_loaded()
    actual(f"Returned to inventory; cart badge: {inventory.badge_count()}")
    assert inventory.badge_count() == 0
