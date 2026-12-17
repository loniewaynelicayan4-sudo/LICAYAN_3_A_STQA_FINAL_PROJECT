"""Presentation slides, built from the latest run."""
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

from config import config
from utilities.test_catalog import CATALOG

NAVY, RED, WHITE, INK, PALE = (RGBColor.from_string(c) for c in ("132A4C", "E2231A", "FFFFFF", "1F2933", "F2F5F9"))


def box(slide, x, y, w, h, lines, size=18, color=INK, bold=False):
    frame = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
    frame.word_wrap = True
    for i, line in enumerate(lines):
        p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        p.text = line
        p.space_after = Pt(10)
        p.font.size, p.font.color.rgb, p.font.bold = Pt(size), color, bold


def block(slide, x, y, w, h, color):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()


def page(prs, title, bullets=(), width=12.0):
    slide = prs.slides.add_slide(prs.slide_layouts[5])      # "Title Only" layout
    block(slide, 0, 0, 13.333, 1.25, NAVY)
    block(slide, 0, 1.25, 13.333, 0.08, RED)
    head = slide.shapes.title
    slide.shapes._spTree.append(head._element)      # bring the title above the header bar
    head.left, head.top, head.width, head.height = Inches(0.6), Inches(0.2), Inches(12), Inches(0.9)
    head.text = title
    head.text_frame.paragraphs[0].font.size = Pt(30)
    head.text_frame.paragraphs[0].font.color.rgb = WHITE
    if bullets:
        box(slide, 0.7, 1.7, width, 5.3, ["•  " + b for b in bullets], size=20)
    return slide


def grid(slide, rows, y, widths):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(0.7), Inches(y),
                                   Inches(sum(widths)), Inches(0.42 * len(rows)))
    for j, width in enumerate(widths):
        shape.table.columns[j].width = Inches(width)
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            cell = shape.table.cell(i, j)
            cell.text = str(value)
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY if i == 0 else PALE
            font = cell.text_frame.paragraphs[0].font
            font.size, font.color.rgb = Pt(15), WHITE if i == 0 else INK


def build_slides(run, folder, recommendations):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)

    cover = prs.slides.add_slide(prs.slide_layouts[6])
    block(cover, 0, 0, 13.333, 7.5, NAVY)
    block(cover, 0.8, 3.95, 2.0, 0.09, RED)
    box(cover, 0.8, 1.0, 11.5, 2.8, [config.PROJECT_TITLE], size=32, color=WHITE, bold=True)
    box(cover, 0.8, 4.3, 11.5, 2.2, [f"{config.STUDENT_NAME}  |  {config.STUDENT_YEAR} - {config.STUDENT_SECTION}",
                                     config.COURSE, f"Instructor: {config.INSTRUCTOR}"], color=WHITE)

    page(prs, "Purpose and Objectives", [
        "Automate testing of the SauceDemo online store",
        "Check functionality, reliability and usability",
        "Apply Page Object Model, fixtures, parametrization and explicit waits",
        "Report results, evidence and defects honestly",
        "Tools: Python, Selenium WebDriver, Pytest, pytest-html, Chrome, GitHub"])
    page(prs, "The Application: SauceDemo (Swag Labs)", [
        "Login: six demo accounts, one password", "Inventory: six products with sorting",
        "Shopping cart: view, remove, continue shopping", "Checkout: customer information, then overview with 8% tax",
        "Order confirmation and logout"])
    slide = page(prs, "Framework Architecture")
    for i, (name, detail) in enumerate((("Tests", "steps + assertions"), ("Page Objects", "locators + actions"),
                                        ("WebDriver", "explicit waits"), ("SauceDemo", "system under test"))):
        block(slide, 0.7 + i * 3.1, 2.2, 2.6, 1.3, NAVY)
        box(slide, 0.8 + i * 3.1, 2.35, 2.4, 1.0, [name, detail], size=18, color=WHITE)
    box(slide, 0.7, 4.3, 12, 2.5, ["conftest.py: browser setup and teardown, states, screenshots, results",
                                   "test_catalog.py: test case details; generate_reports.py: documents and slides",
                                   "config.py: URL, accounts and timeout"], size=20)
    page(prs, "Page Object Model", [
        "BasePage holds the waits and shared actions",
        "LoginPage, InventoryPage, CartPage, CheckoutPage, OverviewPage hold locators and actions",
        "Tests contain no locators for page actions, so a UI change is fixed in one place",
        "Locator types used: ID, NAME, CSS selector, XPath"])
    slide = page(prs, "Test Coverage")
    modules = list(dict.fromkeys(c["module"] for c in CATALOG.values()))
    grid(slide, [("Module", "Test cases")] + [(m, sum(c["module"] == m for c in CATALOG.values())) for m in modules]
         + [("Total", len(CATALOG))], 1.8, [8, 3.9])
    page(prs, "Live Demonstration", [
        "Positive and negative login:  pytest tests/test_login.py",
        "Products and cart:  pytest tests/test_inventory.py tests/test_cart.py",
        "Checkout and order:  pytest tests/test_checkout.py tests/test_order.py",
        "Full run with HTML report:  pytest --html=reports/test_report.html --self-contained-html",
        "Open reports/test_report.html"])
    slide = page(prs, "Execution Results")
    for i, (label, value) in enumerate((("Total", run["total"]), ("Passed", run["passed"]),
                                        ("Failed", run["failed"]), ("Pass rate", run["rate"]))):
        block(slide, 0.7 + i * 3.1, 2.1, 2.6, 1.8, PALE)
        box(slide, 0.85 + i * 3.1, 2.3, 2.4, 1.5, [str(value), label], size=30, color=NAVY, bold=True)
    box(slide, 0.7, 4.5, 12, 2.2, [f"Skipped: {run['skipped']}. Executed {run['executed_at']}.",
                                   f"Target: {run['url']}  |  {run['browser']}"], size=18)
    for start in range(0, max(len(run["defects"]), 1), 8):
        slide = page(prs, "Failed Tests and Identified Defects")
        rows = [("Test ID", "Finding", "Severity")]
        rows += [(d["tc"], d["title"], d["severity"]) for d in run["defects"][start:start + 8]]
        grid(slide, rows, 1.7, [2.2, 7.9, 1.8])
    page(prs, "Recommendations", recommendations)
    page(prs, "Conclusion", [
        "A repeatable regression suite covering all six modules",
        "Failures were investigated, not hidden: application weaknesses are separated from demo-account anomalies",
        "Next steps: run on Firefox and add the suite to GitHub Actions", "Thank you. Questions?"])

    folder.mkdir(parents=True, exist_ok=True)
    prs.save(folder / "12_Project_Presentation.pptx")
