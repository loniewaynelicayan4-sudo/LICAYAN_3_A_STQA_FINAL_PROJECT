import time

import pytest

from config import config

pytestmark = pytest.mark.regression
PW = config.PASSWORD
MISMATCH = "Username and password do not match"


def case(tc, *values):
    return pytest.param(*values, id=tc, marks=pytest.mark.tc(tc))


@pytest.mark.tc("TC-LOGIN-001")
@pytest.mark.smoke
def test_valid_login(login_page, inventory, actual):
    login_page.login(config.USERNAME, PW)
    assert inventory.is_loaded()
    actual("Redirected to inventory.html; title 'Products' shown")


@pytest.mark.negative
@pytest.mark.parametrize("username,password,expected", [
    case("TC-LOGIN-002", "invalid_user", PW, MISMATCH),
    case("TC-LOGIN-003", "standard_user", "wrong_password", MISMATCH),
    case("TC-LOGIN-004", "", PW, "Username is required"),
    case("TC-LOGIN-005", "standard_user", "", "Password is required"),
    case("TC-LOGIN-006", config.LOCKED_USER, PW, "this user has been locked out"),
    case("TC-LOGIN-007", "", "", "Username is required"),
    case("TC-LOGIN-008", "STANDARD_USER", PW, MISMATCH),
    case("TC-LOGIN-009", "a" * 500, "b" * 500, MISMATCH),
])
def test_rejected_login(login_page, actual, username, password, expected):
    login_page.login(username, password)
    message = login_page.error_message()
    actual(f"Error shown: {message}")
    assert expected in message
    assert "inventory" not in login_page.driver.current_url


@pytest.mark.tc("TC-LOGIN-010")
def test_error_can_be_dismissed(login_page, actual):
    login_page.submit()
    login_page.click(login_page.ERROR_CLOSE)
    remaining = login_page.count(login_page.ERROR_MESSAGE)
    actual(f"Error elements after clicking X: {remaining}")
    assert remaining == 0


@pytest.mark.tc("TC-LOGIN-011")
def test_performance_glitch_login_time(login_page, inventory, actual):
    login_page.enter_credentials(config.PERFORMANCE_USER, PW)
    start = time.perf_counter()
    login_page.submit()
    assert inventory.is_loaded()
    seconds = time.perf_counter() - start
    actual(f"Inventory usable after {seconds:.2f} s (limit {config.PERFORMANCE_LIMIT} s)")
    assert seconds <= config.PERFORMANCE_LIMIT, f"Login took {seconds:.2f} s"


@pytest.mark.tc("TC-LOGIN-012")
def test_login_page_elements(login_page, actual):
    login_page.driver.refresh()
    for locator in (login_page.LOGO, login_page.USERNAME, login_page.PASSWORD,
                    login_page.LOGIN_BUTTON):
        assert login_page.is_visible(locator), f"Missing element {locator}"
    actual("Logo, username, password and Login button visible after refresh")
