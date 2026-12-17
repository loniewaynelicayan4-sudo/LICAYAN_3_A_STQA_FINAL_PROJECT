"""Central settings. Change values here, not inside the tests."""
BASE_URL = "https://www.saucedemo.com/"
BROWSER = "chrome"
TIMEOUT = 10                    # seconds used by every explicit wait
PERFORMANCE_LIMIT = 3.0         # seconds allowed from Login click to inventory
TAX_RATE = "0.08"

# Public demo accounts published on the SauceDemo login page
USERNAME = "standard_user"
PASSWORD = "secret_sauce"
LOCKED_USER = "locked_out_user"
PROBLEM_USER = "problem_user"
PERFORMANCE_USER = "performance_glitch_user"
ERROR_USER = "error_user"
VISUAL_USER = "visual_user"

# Used on the cover pages of the generated documents
STUDENT_NAME = "Lonie Wayne G. Licayan"
STUDENT_FAMILY_NAME = "LICAYAN"
STUDENT_YEAR = "3"
STUDENT_SECTION = "A"
COURSE = "IT-TESTQUA31 - Testing & Quality Assurance"
INSTRUCTOR = "Mr. Joie Velasco"
PROJECT_TITLE = ("Design and Implementation of an Automated Software Testing Framework "
                 "Using Python, Pytest, and Selenium WebDriver: A Case Study of the "
                 "SauceDemo E-Commerce Application")
