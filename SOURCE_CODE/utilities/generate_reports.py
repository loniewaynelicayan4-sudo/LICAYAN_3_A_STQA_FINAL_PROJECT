"""Build every document and the slides from the latest real test run.

Usage:  pytest --html=reports/test_report.html --self-contained-html
        python utilities/generate_reports.py
"""
import json
import tempfile
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from config import config
from utilities.defects import APP, DEFECTS
from utilities.slides import build_slides
from utilities.test_catalog import CATALOG

OUT = ROOT.parent if ROOT.name == "SOURCE_CODE" else ROOT / "reports" / "submission"
NAVY = RGBColor(0x13, 0x2A, 0x4C)
MODULES = list(dict.fromkeys(c["module"] for c in CATALOG.values()))


def load_run():
    path = ROOT / "reports" / "results.json"
    if not path.exists():
        sys.exit("No results found. Run pytest first.")
    if config.STUDENT_SECTION.strip().upper() == "SECTION":
        sys.exit("Set STUDENT_SECTION in config/config.py (e.g. \"A\") before generating documents.")
    run = json.loads(path.read_text(encoding="utf-8"))
    empty = dict(status="SKIPPED", actual="Not run", error="", screenshot="", duration=0)
    run["results"] = {tid: run["results"].get(tid, dict(empty)) for tid in CATALOG}
    s = [r["status"] for r in run["results"].values()]
    run["total"], run["passed"] = len(s), s.count("PASS")
    run["failed"], run["skipped"] = s.count("FAIL"), s.count("SKIPPED")
    done = run["passed"] + run["failed"]
    run["rate"] = f"{100 * run['passed'] / done:.2f}%" if done else "0%"
    run["local"] = "saucedemo.com" not in run["url"]
    run["defects"] = []
    for tid, r in run["results"].items():
        if r["status"] == "FAIL":
            info = DEFECTS.get(tid, dict(title=f"Unreviewed failure in {tid}", severity="To be assessed",
                                         priority="To be assessed", kind="Needs investigation (may be a script failure)",
                                         cause=r["error"]))
            run["defects"].append(dict(info, tc=tid, bug=f"BUG-{len(run['defects']) + 1:03d}"))
    if run["skipped"]:
        print(f"WARNING: {run['skipped']} test case(s) were not run. Run the whole suite before submitting.")
    return run


def evidence(doc, name, width=5.0):
    """Embed a screenshot (compressed to keep the Word file small) with a caption."""
    source = ROOT / "screenshots" / name
    if not (name and source.exists()):
        return
    try:
        from PIL import Image
        small = Path(tempfile.gettempdir()) / (source.stem + ".jpg")
        Image.open(source).convert("RGB").save(small, "JPEG", quality=75)
        source = small
    except ImportError:
        pass
    doc.add_picture(str(source), width=Inches(width))
    caption = doc.add_paragraph(f"Evidence: {name}")
    caption.runs[0].italic = True


def environment_line(run):
    note = ""
    if run["local"]:
        note = (" NOTE: this run used a local build of the official SauceDemo source code "
                "(github.com/saucelabs/sample-app-web), not the live website.")
    return (f"Executed {run['executed_at']} against {run['url']} using {run['browser']} on "
            f"{run['os']}, Python {run['python']}.{note}")


# ---------- Word helpers ----------
def shade(cell, color):
    props = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), color)
    props.append(shd)


def new_doc(title):
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.left_margin = section.right_margin = Inches(1)
    normal = doc.styles["Normal"]
    normal.font.name, normal.font.size = "Calibri", Pt(11)
    for name, size in (("Heading 1", 15), ("Heading 2", 12.5)):
        style = doc.styles[name]
        style.font.name, style.font.size, style.font.color.rgb = "Calibri", Pt(size), NAVY
    for text, size, bold in ((title.upper(), 18, True), (config.PROJECT_TITLE, 11, False),
                             (f"{config.STUDENT_NAME}  |  Year & Section: {config.STUDENT_YEAR} - {config.STUDENT_SECTION}", 11, True),
                             (f"{config.COURSE}  |  Instructor: {config.INSTRUCTOR}", 10, False)):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(text)
        run.bold, run.font.size = bold, Pt(size)
    footer = section.footer.paragraphs[0]
    footer.text = f"{config.STUDENT_FAMILY_NAME} - IT-TESTQUA31 Final Project - {title}"
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return doc


def table(doc, rows, widths, header=True):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"
    t.autofit = False
    for column, width in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
        column.set(qn("w:w"), str(int(width * 1440)))
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            cell = t.cell(i, j)
            cell.width = Inches(widths[j])
            cell.text = str(value)
            cell.paragraphs[0].runs[0].font.size = Pt(9.5)
            if header and i == 0:
                cell.paragraphs[0].runs[0].bold = True
                shade(cell, "D9E2F3")
    if header:
        mark = OxmlElement("w:tblHeader")
        t.rows[0]._tr.get_or_add_trPr().append(mark)
    if len(rows) <= 14:               # keep short tables on one page
        for row in t.rows[:-1]:
            for cell in row.cells:
                cell.paragraphs[0].paragraph_format.keep_with_next = True
    doc.add_paragraph()
    return t


def sections(doc, content):
    """content = [(heading, paragraph-or-list-of-bullets), ...]"""
    for heading, body in content:
        doc.add_heading(heading, level=1)
        if isinstance(body, str):
            doc.add_paragraph(body)
        else:
            for item in body:
                doc.add_paragraph(item, style="List Bullet")


def save(doc, folder, name):
    (OUT / folder).mkdir(parents=True, exist_ok=True)
    doc.save(OUT / folder / name)


# ---------- the documents ----------
def project_description():
    doc = new_doc("Project Title and Description")
    sections(doc, [
        ("Project Title", config.PROJECT_TITLE),
        ("Overview", "This project is an automated testing framework for SauceDemo (Swag Labs), a demonstration "
                     "online store where a user logs in, browses products, manages a cart, checks out and logs out. "
                     "It is written in Python with Selenium WebDriver and Pytest and follows the Page Object Model."),
        ("Objectives", [
            "Apply software testing principles to a real web application.",
            "Automate positive, negative, boundary, functional, UI, data validation and regression tests.",
            "Organize the code with the Page Object Model, Pytest fixtures and parametrization.",
            "Use explicit waits so that tests are reliable without fixed delays.",
            "Produce HTML reports, screenshot evidence, defect reports and test documentation."]),
        ("Modules Covered", MODULES),
        ("Testing Approach", "Black-box testing through the user interface. Each test starts a new browser, so no "
                             "test depends on the result of another."),
    ])
    save(doc, "DOCUMENTATION", "01_Project_Title_and_Description.docx")


def srs():
    doc = new_doc("Software Requirements Specification")
    sections(doc, [
        ("1. Purpose", "This SRS states the behaviour expected of SauceDemo so it can be tested. SauceDemo has no "
                       "published specification, so these requirements were derived from the project guidelines, "
                       "the application's behaviour and common e-commerce practice."),
        ("2. Scope and Users", "Web application used through Google Chrome or Firefox by a registered shopper. "
                               "Six public demo accounts are provided, all using the password secret_sauce."),
    ])
    doc.add_heading("3. Functional Requirements", level=1)
    fr = [("FR-01", "The system shall log in valid users and reject invalid, empty or locked-out credentials with a message.", "TC-LOGIN-001 to 010, 012"),
          ("FR-02", "The system shall list six products with name, description, price and image.", "TC-PROD-001 to 004, 012 to 014"),
          ("FR-03", "Users shall add and remove products, and the cart badge shall match the cart.", "TC-PROD-005 to 007, 016"),
          ("FR-04", "Users shall sort products by name and price.", "TC-PROD-008 to 011, 015"),
          ("FR-05", "The cart shall show selected products, quantity and price, and keep them while browsing.", "TC-CART-001 to 008"),
          ("FR-06", "Checkout shall require a meaningful first name, last name and postal code.", "TC-CHK-001 to 009"),
          ("FR-07", "The overview shall show items, item total, 8% tax and total; users may cancel or finish.", "TC-OVR-001 to 006"),
          ("FR-08", "Checkout shall not be available for an empty cart.", "TC-OVR-007"),
          ("FR-09", "A finished order shall show a confirmation and empty the cart.", "TC-ORD-001 to 003"),
          ("FR-10", "Logout shall end access to protected pages.", "TC-ORD-004 to 006")]
    table(doc, [("ID", "Requirement", "Traceability (Test Cases)")] + fr, [0.7, 4.0, 1.8])
    doc.add_heading("4. Non-Functional Requirements", level=1)
    table(doc, [("ID", "Category", "Requirement", "Verified by"),
                ("NFR-01", "Performance", "Inventory shall be usable within 3 seconds after login.", "TC-LOGIN-011"),
                ("NFR-02", "Usability", "Errors shall be clear and dismissible.", "TC-LOGIN-004, 010"),
                ("NFR-03", "Security", "Protected pages shall require a logged-in session.", "TC-ORD-005, 006"),
                ("NFR-04", "Reliability", "State shall survive refresh and Back navigation.", "TC-CART-008"),
                ("NFR-05", "Compatibility", "The system should work on Chrome and Firefox.", "--browser-name option")],
          [0.7, 1.2, 3.1, 1.5])
    save(doc, "DOCUMENTATION", "02_Software_Requirements_Specification.docx")


def test_plan():
    doc = new_doc("Test Plan")
    sections(doc, [
        ("1. Scope", [f"In scope: {', '.join(MODULES)}.",
                      "Out of scope: real payment, server or database testing, load and penetration testing."]),
        ("2. Objectives", "Verify functionality, reliability and usability; find and document defects; build a repeatable regression suite."),
        ("3. Testing Types", ["Functional and positive testing of normal shopping flows.",
                              "Negative and boundary testing: empty, whitespace, very long and invalid input; empty cart.",
                              "UI and data validation: elements, images, prices, subtotal, tax and total.",
                              "Regression: the whole suite is re-run after any change (pytest -m regression).",
                              "Cross-browser: Chrome, then Firefox if available (--browser-name firefox).",
                              "Exception testing: timeouts, unexpected alerts and missing elements."]),
        ("4. Resources", ["Tester: " + config.STUDENT_NAME, "Laptop with internet, Google Chrome, VS Code, Git and GitHub.",
                          "Python 3, Selenium WebDriver, Pytest, pytest-html, pytest-xdist, pytest-rerunfailures."]),
    ])
    doc.add_heading("5. Schedule", level=1)
    table(doc, [("Phase", "Activity", "Output"), ("Week 1", "Study application and requirements", "SRS, Test Plan"),
                ("Week 2", "Design scenarios and test cases", "Scenarios, Test Cases"),
                ("Week 3", "Build page objects and tests", "Source code"),
                ("Week 4", "Execute, investigate failures, retest", "Reports, defect log"),
                ("Week 5", "Documentation and presentation", "Final submission")], [1.0, 3.2, 2.3])
    sections(doc, [
        ("6. Entry and Exit Criteria", ["Entry: application reachable and tools installed.",
                                        "Exit: every test case executed, every failure investigated and reports generated."]),
        ("7. Risks and Mitigation", ["Slow network: explicit waits of up to 10 seconds.",
                                     "Browser password popup: disabled through Chrome preferences.",
                                     "State carried between tests: a new browser for each test.",
                                     "Application changes: locators are kept only in page classes."]),
    ])
    save(doc, "DOCUMENTATION", "03_Test_Plan.docx")


def scenarios():
    doc = new_doc("Test Scenarios")
    for module in MODULES:
        doc.add_heading(module, level=1)
        rows = [("Test ID", "Scenario", "Type")]
        rows += [(t, c["scenario"], c["type"]) for t, c in CATALOG.items() if c["module"] == module]
        table(doc, rows, [1.3, 3.4, 1.8])
    save(doc, "DOCUMENTATION", "04_Test_Scenarios.docx")


def test_cases(run):
    doc = new_doc("Test Case Documentation")
    doc.add_paragraph(environment_line(run))
    for module in MODULES:
        doc.add_heading(module, level=1)
        for tid, c in CATALOG.items():
            if c["module"] != module:
                continue
            r = run["results"][tid]
            doc.add_heading(tid, level=2)
            remarks = f"Screenshot: {r['screenshot']}" if r["screenshot"] else "-"
            t = table(doc, [("Field", "Description"), ("Test Case ID", tid), ("Module", module),
                            ("Test Scenario", c["scenario"]), ("Preconditions", c["preconditions"]),
                            ("Test Data", c["data"]), ("Test Steps", c["steps"]),
                            ("Expected Result", c["expected"]), ("Actual Result", r["actual"] or r["error"]),
                            ("Status", r["status"]), ("Remarks", remarks)], [1.6, 4.9])
            shade(t.cell(9, 1), {"PASS": "E2EFDA", "FAIL": "FBE4E4"}.get(r["status"], "FFF2CC"))
            evidence(doc, r["screenshot"])
    save(doc, "TEST_CASES", "05_Test_Cases.docx")

    wb = Workbook()
    ws = wb.active
    ws.title = "Test Cases"
    head = ["Test Case ID", "Module", "Test Scenario", "Type", "Priority", "Preconditions", "Test Data",
            "Test Steps", "Expected Result", "Actual Result", "Status", "Remarks"]
    ws.append(head)
    for tid, c in CATALOG.items():
        r = run["results"][tid]
        ws.append([tid, c["module"], c["scenario"], c["type"], c["priority"], c["preconditions"], c["data"],
                   c["steps"], c["expected"], r["actual"] or r["error"], r["status"], r["screenshot"]])
    for letter, width in zip("ABCDEFGHIJKL", (15, 24, 36, 22, 10, 36, 28, 34, 36, 50, 10, 30)):
        ws.column_dimensions[letter].width = width
    for row in ws.iter_rows():
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    for cell in ws[1]:
        cell.font, cell.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="132A4C")
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions
    wb.save(OUT / "TEST_CASES" / "Test_Cases_Matrix.xlsx")


def summary_rows(run):
    return [("Test Result", "Number"), ("Total Test Cases", run["total"]), ("Passed", run["passed"]),
            ("Failed", run["failed"]), ("Skipped", run["skipped"]), ("Pass Rate", run["rate"])]


def execution_report(run):
    doc = new_doc("Test Execution Report")
    doc.add_paragraph(environment_line(run))
    doc.add_heading("Summary", level=1)
    table(doc, summary_rows(run), [3, 1.5])
    doc.add_paragraph(f"Pass Rate = Passed / (Passed + Failed) x 100 = {run['passed']} / "
                      f"{run['passed'] + run['failed']} x 100 = {run['rate']}. Skipped tests are excluded.")
    doc.add_heading("Detailed Results", level=1)
    rows = [("Test ID", "Scenario", "Status", "Seconds")]
    rows += [(t, CATALOG[t]["scenario"], r["status"], f"{r['duration']:.2f}") for t, r in run["results"].items()]
    table(doc, rows, [1.3, 3.7, 0.7, 0.8])
    doc.add_heading("Screenshot Evidence", level=1)
    doc.add_paragraph("One screenshot was captured automatically for every executed test. "
                      "File names start with PASS_ or FAIL_.")
    rows = [("Test ID", "Status", "Screenshot file")]
    rows += [(t, r["status"], r["screenshot"] or "-") for t, r in run["results"].items()]
    table(doc, rows, [1.3, 0.8, 4.4])
    save(doc, "TEST_REPORTS", "07_Test_Execution_Report.docx")


def bug_report(run):
    doc = new_doc("Defect / Bug Report")
    doc.add_paragraph(environment_line(run))
    doc.add_paragraph("A failed test does not automatically mean the application has a bug. Each failure below "
                      "is classified after review: a weakness affecting a normal user, or behaviour that a special "
                      "demo account shows on purpose.")
    if not run["defects"]:
        doc.add_paragraph("No test failed in this run.")
    else:
        table(doc, [("Bug ID", "Title", "Severity", "Classification")] +
              [(d["bug"], d["title"], d["severity"], "Application" if d["kind"] == APP else
                ("Demo anomaly" if d["kind"].startswith("Intentional") else "To investigate")) for d in run["defects"]],
              [0.8, 3.4, 0.8, 1.5])
    for d in run["defects"]:
        c, r = CATALOG[d["tc"]], run["results"][d["tc"]]
        doc.add_heading(f"{d['bug']}: {d['title']}", level=1)
        table(doc, [("Field", "Description"), ("Bug ID", d["bug"]), ("Module", c["module"]), ("Bug Title", d["title"]),
                    ("Severity", d["severity"]), ("Priority", d["priority"]),
                    ("Steps to Reproduce", f"Precondition: {c['preconditions']}. Data: {c['data']}. Steps: {c['steps']}."),
                    ("Expected Result", c["expected"]), ("Actual Result", r["actual"] or r["error"]),
                    ("Evidence", f"{r['screenshot'] or 'Test log'} ({d['tc']})"), ("Status", "Open"),
                    ("Classification", d["kind"]), ("Likely Cause", d["cause"])], [1.6, 4.9])
        shot = ROOT / "screenshots" / r["screenshot"]
        if r["screenshot"] and shot.exists():
            doc.add_picture(str(shot), width=Inches(5.5))
    save(doc, "BUG_REPORTS", "08_Defect_Bug_Report.docx")


def recommendations(run):
    failed = {d["tc"] for d in run["defects"]}
    items = []
    if "TC-OVR-007" in failed:
        items.append("Disable Checkout, or show a message, when the cart is empty.")
    if "TC-CHK-008" in failed:
        items.append("Trim customer information and reject blank values.")
    if any(d["kind"] != APP for d in run["defects"]):
        items.append("In a real product, fix the image, price, sorting, cart, form and speed problems seen on the special accounts.")
    return items + ["Run the regression suite after every change and on both Chrome and Firefox."]


def summary_report(run):
    doc = new_doc("Test Summary Report")
    doc.add_paragraph(environment_line(run))
    doc.add_heading("1. Overall Results", level=1)
    table(doc, summary_rows(run), [3, 1.5])
    doc.add_heading("2. Results per Module", level=1)
    rows = [("Module", "Total", "Passed", "Failed", "Skipped")]
    for m in MODULES:
        s = [run["results"][t]["status"] for t, c in CATALOG.items() if c["module"] == m]
        rows.append((m, len(s), s.count("PASS"), s.count("FAIL"), s.count("SKIPPED")))
    table(doc, rows, [2.9, 0.9, 0.9, 0.9, 0.9])
    doc.add_heading("3. Cross-browser Status", level=1)
    rows = [("Browser", "Result")]
    for name in ("chrome", "firefox"):
        path = ROOT / "reports" / f"results_{name}.json"
        if path.exists():
            s = [r["status"] for r in json.loads(path.read_text(encoding="utf-8"))["results"].values()]
            rows.append((name.title(), f"{s.count('PASS')} passed, {s.count('FAIL')} failed, {len(s)} executed"))
        else:
            rows.append((name.title(), "Not executed"))
    table(doc, rows, [2, 4.5])
    app = sum(d["kind"] == APP for d in run["defects"])
    sections(doc, [
        ("4. Conclusion", f"{run['passed']} of {run['passed'] + run['failed']} executed tests passed ({run['rate']}). "
                          f"Of the {run['failed']} failures, {app} are weaknesses that affect a normal user and "
                          f"{run['failed'] - app} come from the intentionally defective demo accounts "
                          f"({', '.join(d['tc'] for d in run['defects'] if d['kind'] != APP)}); "
                          "these are recorded as observations, not application defects."),
        ("5. Recommendations", recommendations(run)),
    ])
    save(doc, "TEST_REPORTS", "09_Test_Summary_Report.docx")


def user_manual():
    doc = new_doc("User Manual")
    sections(doc, [
        ("1. Requirements", ["Python 3.10 or newer (tick 'Add Python to PATH' when installing).",
                             "Google Chrome, internet connection, VS Code and Git.",
                             "Firefox is optional. Selenium Manager downloads the browser driver automatically."]),
        ("2. Installation", "Extract the ZIP, open the SOURCE_CODE folder in VS Code, open a terminal and run:"),
    ])
    for line in ("python -m venv venv", "venv\\Scripts\\activate        (Linux/Mac: source venv/bin/activate)",
                 "pip install -r requirements.txt"):
        doc.add_paragraph(line).runs[0].font.name = "Consolas"
    doc.add_heading("3. Running the Tests", level=1)
    table(doc, [("Purpose", "Command"), ("Everything plus documents (Windows)", "run_all.bat"),
                ("All tests", "pytest"), ("One module", "pytest tests/test_login.py"),
                ("HTML report", "pytest --html=reports/test_report.html --self-contained-html"),
                ("Detailed summary", "pytest -v -ra"), ("Without a window", "pytest --headless"),
                ("Parallel", "pytest -n 4"), ("Rerun failures once", "pytest --reruns 1"),
                ("Smoke tests", "pytest -m smoke"), ("Regression tests", "pytest -m regression"),
                ("Firefox", "pytest --browser-name firefox"),
                ("Rebuild documents", "python utilities/generate_reports.py")], [2.3, 4.2])
    sections(doc, [
        ("4. Where to Find Results", ["reports/test_report.html: HTML report.", "screenshots/: one image for every executed test (PASS_ and FAIL_ prefixes).",
                                      "The submission folders: documents rebuilt from the latest run."]),
        ("5. Troubleshooting", ["'pytest' is not recognized: use python -m pytest.",
                                "Driver error: update Chrome and run pip install -U selenium.",
                                "Timeouts: check the internet connection, or raise TIMEOUT in config/config.py.",
                                "Some tests fail on purpose: see the Defect Report."]),
    ])
    save(doc, "DOCUMENTATION", "10_User_Manual.docx")


def technical_doc():
    doc = new_doc("Technical Documentation")
    sections(doc, [("1. Architecture", "Tests call page objects, page objects call Selenium, and Selenium drives the "
                                       "browser. Test data and expected results for documentation live in one "
                                       "catalogue. A Pytest hook saves results, and a generator turns them into reports."),
                   ("2. Flow", "tests/  ->  pages/  ->  Selenium WebDriver  ->  Browser  ->  SauceDemo")])
    doc.add_heading("3. Components", level=1)
    table(doc, [("File", "Responsibility"), ("config/config.py", "URL, accounts, timeout, student details"),
                ("conftest.py", "Command options, browser and state fixtures, screenshot and result hooks"),
                ("pytest.ini", "Test discovery, options and markers"), ("pages/base_page.py", "Explicit waits and shared actions"),
                ("pages/*_page.py", "Locators and actions of one screen each"), ("tests/test_*.py", "Steps and assertions"),
                ("utilities/helpers.py", "Catalog prices, money rounding, unique screenshot names"),
                ("utilities/test_catalog.py", "Test case details used by the documents"),
                ("utilities/defects.py", "Reviewed analysis of known failures"),
                ("utilities/generate_reports.py, slides.py", "Build documents and slides from results.json")], [2.4, 4.1])
    doc.add_heading("4. Required Concepts", level=1)
    table(doc, [("Concept", "Where it is used"), ("WebDriver initialization", "conftest.py _create_browser"),
                ("Locators: ID, NAME, CSS, XPath", "pages/login_page.py"),
                ("get(), back(), refresh()", "BasePage.visit, TC-CART-008, TC-ORD-006"),
                ("click(), send_keys()", "BasePage.click and type"), ("Assertions", "All files in tests/"),
                ("Explicit waits", "BasePage (WebDriverWait); no time.sleep and no implicit wait"),
                ("Fixtures with setup and teardown", "driver fixture: yield, then quit"),
                ("Parametrization", "Login, sorting and required-field tests"), ("Page Object Model", "pages/"),
                ("Exception handling", "BasePage.is_visible, TC-PROD-015, screenshot hook"),
                ("Screenshot capture", "pytest_runtest_makereport"), ("HTML reporting", "pytest-html")], [2.8, 3.7])
    sections(doc, [("5. Design Decisions", [
        "Only explicit waits are used: mixing implicit and explicit waits gives unpredictable timeouts.",
        "A new browser per test keeps tests independent, so they can run in parallel.",
        "Money is compared with Decimal to avoid floating-point rounding errors.",
        "Screenshot names contain the test ID, worker ID and microsecond time, so parallel runs never overwrite them.",
        "Expected values are asserted separately for every parameter."])])
    save(doc, "DOCUMENTATION", "11_Technical_Documentation.docx")


def copy_evidence(run):
    shots = OUT / "SCREENSHOTS"
    shutil.rmtree(shots, ignore_errors=True)
    shots.mkdir(parents=True)
    for tid, r in run["results"].items():
        source = ROOT / "screenshots" / r["screenshot"]
        if r["screenshot"] and source.exists():
            shutil.copy(source, shots / r["screenshot"])
    html = ROOT / "reports" / "test_report.html"
    if html.exists():
        shutil.copy(html, OUT / "TEST_REPORTS" / "test_report.html")


def main():
    run = load_run()
    project_description()
    srs()
    test_plan()
    scenarios()
    test_cases(run)
    execution_report(run)
    bug_report(run)
    summary_report(run)
    user_manual()
    technical_doc()
    copy_evidence(run)
    build_slides(run, OUT / "PRESENTATION", recommendations(run))
    print(f"Done: {run['passed']} passed, {run['failed']} failed, {run['skipped']} skipped ({run['rate']}). Output: {OUT}")


if __name__ == "__main__":
    main()
