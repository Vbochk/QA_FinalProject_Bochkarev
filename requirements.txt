# QA_FinalProject_Bochkarev

Дипломный проект по автоматизации тестирования раздела **Meal Plan** веб-приложения [Tandoor](https://app.tandoor.dev).

[![pipeline status](https://gitlab.com/legiononc-group/qa_finalproject_bochkarev/badges/main/pipeline.svg)](https://gitlab.com/legiononc-group/qa_finalproject_bochkarev/-/commits/main)

---

## Описание проекта

Проект реализует smoke-тестирование раздела Meal Plan приложения Tandoor — сервиса для управления рецептами и планирования питания. Автотесты проверяют ключевые пользовательские сценарии через API и веб-интерфейс.

**Стек технологий:** Python 3.11, Selenium WebDriver, pytest, Allure, GitLab CI/CD, Docker.

---

## Требования

- Python 3.11+ .
- Google Chrome
- Docker (для CI/CD)
- Git

---

## Установка и запуск

### 1. Клонируйте репозиторий

```bash
git clone https://gitlab.com/legiononc-group/qa_finalproject_bochkarev.git
cd qa_finalproject_bochkarev
```

### 2. Создайте виртуальное окружение

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Установите зависимости

```bash
pip install -r requirements.txt
```

### 4. Настройте переменные окружения

Создайте файл `.env` в корне проекта:

```env
BASE_URL=https://app.tandoor.dev
TANDOOR_TOKEN=ваш_api_токен
TANDOOR_USERNAME=ваш_email
TANDOOR_PASSWORD=ваш_пароль
```

Как получить API-токен: авторизуйтесь в Tandoor → Settings → API → создайте токен с правами write.

### 5. Инициализируйте тестовые данные (опционально)

Создайте тестовые рецепты и типы питания если их нет:
```bash
python utils/init_test_data.py
```

Импортируйте рецепты по URL и сгенерируйте тестовые данные:
```bash
python utils/generate_test_data.py
```
### 6. Запустите тесты

```bash
# Все тесты
pytest -v

# Только API-тесты
pytest -m api -v

# Только UI-тесты
pytest -m ui -v

# С генерацией Allure-отчёта
pytest --alluredir=allure-results -v
```

### 7. Откройте Allure-отчёт

```bash
allure serve allure-results
```

---

## Структура проекта

```
qa_finalproject_bochkarev/
├── api/
│   ├── __init__.py
│   └── client.py               # API-клиент для Tandoor
├── data/
│   ├── recipe_urls.json        # URL рецептов для импорта
│   └── test_meal_types.json
├── pages/
│   ├── __init__.py
│   ├── base_page.py            # Базовый класс страниц
│   ├── login_page.py           # Страница авторизации
│   ├── meal_plan_page.py       # Страница планирования питания
│   ├── shopping_list_page.py   # Страница списка покупок
│   └── components/
│       ├── __init__.py
│       ├── meal_plan_form.py   # Форма создания плана
│       └── header_component.py
├── tests/
│   ├── __init__.py
│   ├── test_api_client.py      # API-тесты
│   └── test_meal_plan_ui.py    # UI-тесты
├── utils/
│   ├── generate_test_data.py
│   └── init_test_data.py
├── .env                        # Переменные окружения (не в git)
├── .gitignore
├── .gitlab-ci.yml              # CI/CD конфигурация
├── conftest.py                 # Фикстуры pytest
├── pytest.ini                  # Конфигурация pytest
├── requirements.txt            # Зависимости
└── README.md
```

---

## Реализованные сценарии тестирования

### API-тесты (`tests/test_api_client.py`)

| № | Сценарий |
|---|----------|
| 1 | Получение списка рецептов возвращает поле results |
| 2 | Создание нового рецепта через API |
| 3 | Удалённый рецепт возвращает 404 |
| 4 | Соединение с API устанавливается успешно |
| 5 | Некорректный токен возвращает ошибку авторизации |
| 6 | Получение списка типов питания |
| 7 | Получение всех типов питания |
| 8 | Создание и удаление типа питания |
| 9 | Создание и удаление Meal Plan |
| 10 | Получение списка покупок |

### UI-тесты (`tests/test_meal_plan_ui.py`)

| № | Сценарий |
|---|----------|
| 1 | Создание Meal Plan через веб-интерфейс |
| 2 | Просмотр Meal Plan в календаре |
| 3 | Удаление Meal Plan через UI с проверкой через API (404) |
| 4 | Shopping List отображается корректно |
| 5 | Создание Meal Plan с добавлением в Shopping List |

---

## CI/CD

Пайплайн запускается автоматически при каждом пуше в ветку `main`.

**Этапы:** `test_api` → `test_ui` → `generate_report` → `pages`

**Allure-отчёт:** https://legiononc-group.gitlab.io/qa_finalproject_bochkarev/

## Запуск через GitLab CI

### Требования Docker

Перед запуском пайплайна убедитесь что Docker Desktop запущен и следующие контейнеры активны:

| Контейнер | Образ |
|---|---|
| `gitlab-runner` | [gitlab/gitlab-runner:latest](https://hub.docker.com/r/gitlab/gitlab-runner) |
| `selenium` | [selenium/standalone-chrome:latest](https://hub.docker.com/r/selenium/standalone-chrome) |

### Запуск контейнеров
```bash
# GitLab Runner
docker run -d \
  --name gitlab-runner \
  --restart always \
  -v /srv/gitlab-runner/config:/etc/gitlab-runner \
  -v /var/run/docker.sock:/var/run/docker.sock \
  gitlab/gitlab-runner:latest
  
---

### Переменные CI/CD (Settings → CI/CD → Variables)

| Переменная | Описание |
|---|---|
| `BASE_URL` | URL приложения Tandoor |
| `TANDOOR_TOKEN` | API-токен |
| `TANDOOR_USERNAME` | Email пользователя |
| `TANDOOR_PASSWORD` | Пароль пользователя |

---

## Используемые библиотеки

| Библиотека | Назначение |
|---|---|
| pytest | Фреймворк для тестов |
| selenium | WebDriver для UI-тестов |
| allure-pytest | Генерация отчётов |
| requests | HTTP-запросы к API |
| python-dotenv | Загрузка переменных окружения |
| webdriver-manager | Управление ChromeDriver |

---

## Паттерны проектирования

- **Page Object Model** — каждая страница описана отдельным классом
- **Component Object** — переиспользуемые компоненты (форма создания плана, хедер)
- **Fixture Pattern** — подготовка и очистка тестовых данных через pytest fixtures

---

## Особенности приложения

- Поля выбора рецепта и типа питания — кастомный multiselect, не нативный `<select>`
- Форма создания плана открывается кликом по ячейке календаря
- После сохранения формы требуется закрытие через крестик


---

