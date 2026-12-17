"""One record per test case. The tests and the documents both read from here."""
CATALOG = {}


def _add(tid, module, scenario, kind, priority, pre, data, steps, expected):
    CATALOG[tid] = dict(module=module, scenario=scenario, type=kind, priority=priority,
                        preconditions=pre, data=data, steps=steps, expected=expected)


L, P, C, K, O, R = ("Login and Authentication", "Product Inventory", "Shopping Cart",
                    "Checkout Information", "Checkout Overview", "Order Completion and Logout")
LP = "User is on the login page"
IP = "Logged in as standard_user; inventory page open; cart empty"
CP = "Logged in as standard_user; Backpack is in the cart; cart page open"
KP = "Logged in as standard_user; Backpack in cart; checkout information page open"
OP = "Logged in as standard_user; Backpack and Bike Light in cart; valid information submitted"
LS = "Enter username; enter password; click Login"

_add("TC-LOGIN-001", L, "Login using valid credentials", "Positive / Functional", "High", LP, "standard_user / secret_sauce", LS, "Redirects to the inventory page")
_add("TC-LOGIN-002", L, "Login using invalid username", "Negative", "High", LP, "invalid_user / secret_sauce", LS, "Error: Username and password do not match any user")
_add("TC-LOGIN-003", L, "Login using invalid password", "Negative", "High", LP, "standard_user / wrong_password", LS, "Error: Username and password do not match any user")
_add("TC-LOGIN-004", L, "Login with empty username", "Negative / Boundary", "High", LP, "(empty) / secret_sauce", LS, "Error: Username is required")
_add("TC-LOGIN-005", L, "Login with empty password", "Negative / Boundary", "High", LP, "standard_user / (empty)", LS, "Error: Password is required")
_add("TC-LOGIN-006", L, "Login with locked-out account", "Negative", "High", LP, "locked_out_user / secret_sauce", LS, "Error: this user has been locked out")
_add("TC-LOGIN-007", L, "Login with both fields empty", "Negative / Boundary", "Medium", LP, "(empty) / (empty)", "Click Login", "Error: Username is required")
_add("TC-LOGIN-008", L, "Username is case sensitive", "Negative / Boundary", "Medium", LP, "STANDARD_USER / secret_sauce", LS, "Login is rejected with a mismatch error")
_add("TC-LOGIN-009", L, "Very long input is rejected safely", "Boundary", "Low", LP, "500 characters / 500 characters", LS, "Mismatch error; page stays usable")
_add("TC-LOGIN-010", L, "Error message can be dismissed", "UI", "Low", LP, "Empty fields", "Click Login; click the X on the error", "Error message disappears")
_add("TC-LOGIN-011", L, "Login response time for performance_glitch_user", "Performance observation", "Medium", LP, "performance_glitch_user / secret_sauce", "Log in; time until inventory is usable", "Inventory is usable within 3 seconds")
_add("TC-LOGIN-012", L, "Login page elements are displayed", "UI", "Medium", LP, "None", "Open the site; refresh; inspect the page", "Logo, both fields and Login button are visible")

_add("TC-PROD-001", P, "Verify inventory page loading", "Functional", "High", IP, "standard_user", "Log in; refresh the page", "Inventory page is displayed with title Products")
_add("TC-PROD-002", P, "Verify product count", "Functional", "High", IP, "None", "Count the product cards", "6 products are displayed")
_add("TC-PROD-003", P, "Verify product names", "UI / Data validation", "Medium", IP, "Catalog names", "Read all product names", "All 6 catalog names are visible")
_add("TC-PROD-004", P, "Verify product prices", "Data validation", "High", IP, "Catalog prices", "Read name and price of each product", "Each price matches the catalog")
_add("TC-PROD-005", P, "Add one product to cart", "Positive", "High", IP, "Sauce Labs Backpack", "Click Add to cart", "Cart badge displays 1")
_add("TC-PROD-006", P, "Add multiple products", "Positive / Boundary", "High", IP, "All 6 products", "Click every Add to cart button", "Cart badge displays 6")
_add("TC-PROD-007", P, "Remove product from inventory", "Functional", "High", IP, "Backpack, Bike Light", "Add two products; remove one", "Cart badge changes from 2 to 1")
for tid, name, order in (("TC-PROD-008", "Sort products A to Z", "Names in alphabetical order"),
                         ("TC-PROD-009", "Sort products Z to A", "Names in reverse alphabetical order"),
                         ("TC-PROD-010", "Sort products by price low to high", "Prices in ascending order"),
                         ("TC-PROD-011", "Sort products by price high to low", "Prices in descending order")):
    _add(tid, P, name, "Functional", "Medium", IP, "Sort dropdown", "Choose the sort option", order)
_add("TC-PROD-012", P, "Verify product descriptions", "UI", "Low", IP, "None", "Read each description", "6 non-empty descriptions are shown")
_add("TC-PROD-013", P, "Product images for problem_user", "UI anomaly", "Medium", "Logged in as problem_user", "problem_user", "Collect the image sources", "6 different product images")
_add("TC-PROD-014", P, "Product prices for visual_user", "Data anomaly", "High", "Logged in as visual_user", "visual_user", "Compare prices with the catalog", "Prices match the catalog")
_add("TC-PROD-015", P, "Sorting for error_user", "Exception / anomaly", "Medium", "Logged in as error_user", "Z to A", "Choose Z to A; handle any alert", "Products are sorted with no error alert")
_add("TC-PROD-016", P, "Add all products as error_user", "Exception / anomaly", "High", "Logged in as error_user", "All 6 products", "Click every Add to cart button", "Cart badge displays 6")

_add("TC-CART-001", C, "Open shopping cart", "Functional", "High", IP, "None", "Click the cart icon", "Cart page is displayed")
_add("TC-CART-002", C, "Verify selected product", "Functional", "High", CP, "Sauce Labs Backpack", "Read the cart list", "Only the Backpack is listed with quantity 1")
_add("TC-CART-003", C, "Verify product price", "Data validation", "High", CP, "$29.99", "Read the price in the cart", "Price is $29.99")
_add("TC-CART-004", C, "Remove product from cart", "Functional", "High", IP, "Backpack, Bike Light", "Add both; open cart; remove the Backpack", "Only the Bike Light remains")
_add("TC-CART-005", C, "Remove all products", "Boundary", "Medium", IP, "3 products", "Add 3; open cart; remove every item", "Cart is empty and badge is gone")
_add("TC-CART-006", C, "Continue shopping", "Functional / Navigation", "Medium", CP, "None", "Click Continue Shopping", "Returns to inventory")
_add("TC-CART-007", C, "Proceed to checkout", "Functional", "High", CP, "None", "Click Checkout", "Checkout information page opens")
_add("TC-CART-008", C, "Cart persists after refresh and browser Back", "Regression / Navigation", "Medium", CP, "Sauce Labs Backpack", "Refresh; continue shopping; press Back", "Backpack is still in the cart")

_add("TC-CHK-001", K, "Submit valid customer information", "Positive", "High", KP, "Juan / Dela Cruz / 6000", "Fill the form; click Continue", "Proceeds to checkout overview")
_add("TC-CHK-002", K, "Submit empty first name", "Negative", "High", KP, "(empty) / Dela Cruz / 6000", "Fill the form; click Continue", "Error: First Name is required")
_add("TC-CHK-003", K, "Submit empty last name", "Negative", "High", KP, "Juan / (empty) / 6000", "Fill the form; click Continue", "Error: Last Name is required")
_add("TC-CHK-004", K, "Submit empty postal code", "Negative", "High", KP, "Juan / Dela Cruz / (empty)", "Fill the form; click Continue", "Error: Postal Code is required")
_add("TC-CHK-005", K, "Submit all fields empty", "Negative / Boundary", "Medium", KP, "All empty", "Click Continue", "Error: First Name is required")
_add("TC-CHK-006", K, "Enter numeric postal code", "Positive / Boundary", "Medium", KP, "Juan / Dela Cruz / 0000000000", "Fill the form; click Continue", "Numeric value is accepted")
_add("TC-CHK-007", K, "Cancel checkout information", "Functional / Navigation", "Medium", KP, "None", "Click Cancel", "Returns to the cart with the item kept")
_add("TC-CHK-008", K, "Reject whitespace-only customer information", "Negative / Boundary", "Medium", KP, "3 spaces in every field", "Fill the form; click Continue", "Validation error; does not proceed")
_add("TC-CHK-009", K, "Last name field for problem_user", "Anomaly", "High", "problem_user on checkout information page", "Juan / Dela Cruz / 6000", "Fill the form; read the field values", "Each field keeps its own value")

_add("TC-OVR-001", O, "Verify checkout item list", "Functional", "High", OP, "2 products", "Read the overview list", "Both selected items are displayed")
_add("TC-OVR-002", O, "Verify item total", "Data validation", "High", OP, "29.99 + 9.99", "Read Item total", "Item total is $39.98")
_add("TC-OVR-003", O, "Verify tax calculation", "Data validation", "High", OP, "8% of item total", "Read Tax", "Tax is $3.20")
_add("TC-OVR-004", O, "Verify final total", "Data validation", "High", OP, "Item total + tax", "Read Total", "Total equals item total plus tax ($43.18)")
_add("TC-OVR-005", O, "Click Cancel on overview", "Functional / Navigation", "Medium", OP, "None", "Click Cancel", "Returns to inventory")
_add("TC-OVR-006", O, "Click Finish", "Positive", "High", OP, "None", "Click Finish", "Order is completed")
_add("TC-OVR-007", O, "Block checkout when the cart is empty", "Negative / Boundary", "High", "Logged in as standard_user; cart empty", "Empty cart", "Open cart; click Checkout", "Checkout is blocked; user stays on the cart")

_add("TC-ORD-001", R, "Complete successful transaction", "End-to-end / Regression", "High", OP, "2 products", "Click Finish", "Confirmation page is displayed")
_add("TC-ORD-002", R, "Verify success message", "UI", "High", OP, "None", "Click Finish; read the message", "Thank-you message and dispatch text are visible")
_add("TC-ORD-003", R, "Click Back Home", "Functional / Navigation", "Medium", OP, "None", "Click Finish; click Back Home", "Returns to inventory with an empty cart")
_add("TC-ORD-004", R, "Logout from application", "Functional", "High", IP, "None", "Open menu; click Logout", "Returns to the login page")
_add("TC-ORD-005", R, "Access inventory after logout", "Security / Negative", "High", "User has logged out", "inventory.html URL", "Open the inventory URL directly", "Access is denied with a message")
_add("TC-ORD-006", R, "Browser Back after logout", "Security / Navigation", "High", "User has logged out", "None", "Press the browser Back button", "Protected page is not shown")
