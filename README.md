[pytest]
markers =
    api: API tests
    ui: UI tests
    smoke: Smoke tests
    regression: Regression tests
addopts = -v -s --alluredir=allure-results
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*