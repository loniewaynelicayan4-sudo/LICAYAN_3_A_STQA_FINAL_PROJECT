"""Analysis of failures that were investigated by hand.

A defect is listed in the report only if its test case really FAILED in the last run.
"""
APP = "Application weakness (affects standard_user)"
DEMO = "Intentional demo-account anomaly (recorded as an observation, per project rules)"

DEFECTS = {
    "TC-OVR-007": dict(title="Checkout can be started with an empty cart", severity="High", priority="High", kind=APP,
                       cause="The Checkout button does not check the number of items before navigating."),
    "TC-CHK-008": dict(title="Whitespace-only customer information is accepted", severity="Medium", priority="Medium", kind=APP,
                       cause="The form checks only that each field is not empty; values are not trimmed."),
    "TC-CHK-009": dict(title="problem_user: typing Last Name overwrites First Name", severity="High", priority="High", kind=DEMO,
                       cause="The Last Name input updates the First Name value for this account, so checkout cannot be completed correctly."),
    "TC-PROD-016": dict(title="error_user: some products cannot be added to the cart", severity="High", priority="High", kind=DEMO,
                        cause="Add to cart raises an error for some product IDs on this account."),
    "TC-PROD-014": dict(title="visual_user: inventory shows incorrect prices", severity="High", priority="Medium", kind=DEMO,
                        cause="Prices shown on the inventory page differ from the catalog for this account."),
    "TC-PROD-013": dict(title="problem_user: all product images are wrong", severity="Medium", priority="Medium", kind=DEMO,
                        cause="Every product points to the same placeholder image."),
    "TC-PROD-015": dict(title="error_user: sorting raises an error alert", severity="Medium", priority="Medium", kind=DEMO,
                        cause="The sort control shows an alert and does not reorder products."),
    "TC-LOGIN-011": dict(title="performance_glitch_user: inventory is slow to load", severity="Low", priority="Medium", kind=DEMO,
                         cause="The account adds an artificial delay when the inventory page renders."),
}
