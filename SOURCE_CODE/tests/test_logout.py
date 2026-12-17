import pytest

pytestmark = pytest.mark.regression


@pytest.mark.tc("TC-ORD-004")
@pytest.mark.smoke
def test_logout(logged_in, login_page, actual):
    logged_in.logout()
    assert login_page.is_visible(login_page.LOGIN_BUTTON)
    assert "inventory" not in login_page.driver.current_url
    actual("Returned to the login page")


@pytest.mark.tc("TC-ORD-005")
@pytest.mark.negative
def test_direct_access_after_logout(logged_in, login_page, actual):
    logged_in.logout()
    logged_in.visit("inventory.html")
    message = login_page.error_message()
    actual(f"Redirected to login: {message}")
    assert "when you are logged in" in message
    assert logged_in.count(logged_in.ITEMS) == 0


@pytest.mark.tc("TC-ORD-006")
@pytest.mark.negative
def test_back_after_logout(logged_in, login_page, actual):
    logged_in.logout()
    login_page.driver.back()
    assert login_page.is_visible(login_page.LOGIN_BUTTON)
    assert logged_in.count(logged_in.ITEMS) == 0
    actual("Back button did not reveal the inventory")
