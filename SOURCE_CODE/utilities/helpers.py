"""Small reusable functions."""
import re
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from config import config

ROOT = Path(__file__).resolve().parent.parent
SCREENSHOT_DIR = ROOT / "screenshots"
REPORT_DIR = ROOT / "reports"

BACKPACK = "Sauce Labs Backpack"
BIKE_LIGHT = "Sauce Labs Bike Light"
BOLT_SHIRT = "Sauce Labs Bolt T-Shirt"
CATALOG_PRICES = {
    BACKPACK: Decimal("29.99"), BIKE_LIGHT: Decimal("9.99"),
    BOLT_SHIRT: Decimal("15.99"), "Sauce Labs Fleece Jacket": Decimal("49.99"),
    "Sauce Labs Onesie": Decimal("7.99"),
    "Test.allTheThings() T-Shirt (Red)": Decimal("15.99"),
}


def money(value):
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def expected_tax(subtotal):
    return money(subtotal * Decimal(config.TAX_RATE))


def screenshot_path(test_id, worker, status="FAIL"):
    """Unique name even when pytest-xdist runs tests in parallel. Prefixed PASS_ or FAIL_."""
    SCREENSHOT_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    safe = re.sub(r"[^A-Za-z0-9_-]+", "_", test_id)
    return SCREENSHOT_DIR / f"{status}_{safe}_{worker}_{stamp}.png"
