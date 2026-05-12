# ============================================================
# GitLab CI/CD — QA_FinalProject_Bochkarev
# ============================================================

image: python:3.11-slim

stages:
  - test_api
  - test_ui
  - report
  - pages

variables:
  PIP_CACHE_DIR: "$CI_PROJECT_DIR/.cache/pip"
  ALLURE_RESULTS_API: "allure-results-api"
  ALLURE_RESULTS_UI: "allure-results-ui"

cache:
  key: "$CI_COMMIT_REF_SLUG"
  paths:
    - .cache/pip

# ============================================================
# STAGE 1: API-тесты
# ============================================================
test_api:
  stage: test_api
  before_script:
    - apt-get update -qq && apt-get install -y -qq curl
    - pip install -r requirements.txt -q
    - echo "BASE_URL = $BASE_URL"
    - echo "TANDOOR_TOKEN = ${TANDOOR_TOKEN:0:5}..."
  script:
    - echo "Запуск API-тестов"
    - pytest tests/test_api_client.py -m api -v --alluredir=$ALLURE_RESULTS_API --tb=short
  artifacts:
    when: always
    paths:
      - $ALLURE_RESULTS_API/
    expire_in: 1 week

# ============================================================
# STAGE 2: UI-тесты
# ============================================================
test_ui:
  stage: test_ui
  services:
    - name: selenium/standalone-chrome:latest
      alias: selenium
  before_script:
    - apt-get update -qq
    - apt-get install -y -qq curl
    - pip install -r requirements.txt -q
    - export BASE_URL="https://app.tandoor.dev"
    - export TANDOOR_TOKEN="${TANDOOR_TOKEN}"
    - export TANDOOR_USERNAME="${TANDOOR_USERNAME}"
    - export TANDOOR_PASSWORD="${TANDOOR_PASSWORD}"
    - SELENIUM_URL=""
    - for subnet in "172.17.0" "172.18.0" "172.19.0"; do for host in $(seq 2 10); do url="http://${subnet}.${host}:4444/wd/hub"; if curl -sf --max-time 1 "${url}/status" 2>/dev/null | grep -q "ready"; then SELENIUM_URL=$url; echo "✅ Selenium найден $SELENIUM_URL"; break 2; fi; done; done
    - if [ -z "$SELENIUM_URL" ]; then echo "❌ Selenium не найден"; exit 1; fi
    - echo "SELENIUM_URL = $SELENIUM_URL"
    - export SELENIUM_URL
    - echo "BASE_URL = $BASE_URL"
    - echo "SELENIUM_URL = $SELENIUM_URL"
    - curl -s $SELENIUM_URL/status | grep -q "ready" && echo "✅ Selenium готов"

  script:
    - echo "Запуск UI-тестов"
    - pytest tests/test_meal_plan_ui.py -m ui -v --alluredir=$ALLURE_RESULTS_UI --tb=short
  artifacts:
    when: always
    paths:
      - $ALLURE_RESULTS_UI/
      - debug_screenshots/
    expire_in: 1 week
  variables:
    CI: "true"
    BASE_URL: "https://app.tandoor.dev"

# ============================================================
# STAGE 3: Генерация Allure-отчёта
# ============================================================
generate_report:
  stage: report
  before_script:
    - apt-get update -qq
    - apt-get install -y -qq default-jre-headless curl
    - curl -sLo allure.tgz https://github.com/allure-framework/allure2/releases/download/2.27.0/allure-2.27.0.tgz
    - tar -xzf allure.tgz -C /opt/
    - ln -sf /opt/allure-2.27.0/bin/allure /usr/local/bin/allure
  script:
    - mkdir -p allure-results
    - cp -r $ALLURE_RESULTS_API/* allure-results/ 2>/dev/null || true
    - cp -r $ALLURE_RESULTS_UI/*  allure-results/ 2>/dev/null || true
    - mkdir -p public
    - allure generate allure-results --clean -o public/
    - echo "Allure-отчёт сгенерирован"
  artifacts:
    when: always
    paths:
      - public/
    expire_in: 1 week
  dependencies:
    - test_api
    - test_ui

# ============================================================
# STAGE 4: GitLab Pages
# ============================================================
pages:
  stage: pages
  script:
    - echo "Публикация на GitLab Pages"
  artifacts:
    paths:
      - public/
    expire_in: 30 days
  dependencies:
    - generate_report
  rules:
    - if: '$CI_COMMIT_BRANCH == "main"'