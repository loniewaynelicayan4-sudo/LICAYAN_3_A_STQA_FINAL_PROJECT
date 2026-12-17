# SauceDemo Automation Framework

Automated testing of https://www.saucedemo.com/ with Python, Pytest, Selenium WebDriver and the Page Object Model.
IT-TESTQUA31 Final Project by Lonie Wayne G. Licayan. Instructor: Mr. Joie Velasco.

## Setup
    python -m venv venv
    venv\Scripts\activate          # Linux/Mac: source venv/bin/activate
    pip install -r requirements.txt

## Run
    pytest                                   # all 58 cases + HTML report + documents
    pytest tests/test_login.py               # one module
    pytest --no-docs                         # skip rebuilding the documents
    pytest -v -ra                            # detailed summary
    pytest -n 4                              # parallel
    pytest --headless                        # no window
    pytest --browser-name firefox            # cross-browser
    python utilities/generate_reports.py     # rebuild documents and slides from the last run

On Windows, double-click `run_all.bat` to do the test run and the documents in one step.

## Structure
    config/      settings          pages/       page objects
    tests/       test scripts      utilities/   helpers, catalogue, report builders
    reports/     HTML report       screenshots/ PASS_/FAIL_ evidence

## Expected failures
Some tests fail because the application behaves differently from the expected result.
They are analyzed in the Defect Report. Do not change assertions just to make them pass.

## Before submitting
1. Set `STUDENT_SECTION` in `config/config.py` (document generators and `make_zip.py` refuse to run until you do).
2. Run `run_all.bat` (or `run_all.sh`). It tests the live site, https://www.saucedemo.com/, in Firefox then Chrome. A full run writes the HTML report and rebuilds every document by itself.
3. Create the ZIP: `python utilities/make_zip.py`.

## Publish to GitHub
    git init
    git add .
    git commit -m "SauceDemo automation final project"
    git branch -M main
    git remote add origin https://github.com/<your-username>/<repo-name>.git
    git push -u origin main
Submit the repository link together with the ZIP.
