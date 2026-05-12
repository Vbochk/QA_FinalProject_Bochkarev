import json
import os
from datetime import date, timedelta
from pathlib import Path
from typing import List, Dict

# Добавляем корневую директорию в путь
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from api.client import TandoorAPIClient

DATA_DIR = Path(__file__).parent.parent / "data"
URLS_FILE = DATA_DIR / "recipe_urls.json"
GENERATED_FILE = DATA_DIR / "generated_test_data.json"


def load_recipe_urls() -> List[str]:
    """Загружает URL рецептов из JSON файла"""
    if not URLS_FILE.exists():
        print(f"Файл {URLS_FILE} не найден")
        return []

    with open(URLS_FILE, encoding="utf-8") as f:
        data = json.load(f)
    return data.get("urls", [])


def import_recipes(client: TandoorAPIClient, urls: List[str]) -> List[Dict]:
    """Импортирует рецепты по URL и возвращает список ID"""
    recipe_ids = []

    for url in urls:
        try:
            print(f"Импортируем: {url}")
            result = client.import_recipe_by_url(url)
            recipe_id = result.get("id")
            if recipe_id:
                recipe_ids.append({
                    "id": recipe_id,
                    "name": result.get("name", "Неизвестно"),
                    "url": url
                })
                print(f"✓ ID={recipe_id}: {result.get('name', '—')}")
        except Exception as e:
            print(f"✗ Ошибка импорта {url}: {e}")

    return recipe_ids


def build_meal_plan_payload(recipe: Dict, days_offset: int = 0) -> Dict:
    """Создаёт payload для плана питания"""
    start = date.today() + timedelta(days=days_offset)
    end = start + timedelta(days=1)

    return {
        "recipe_id": recipe["id"],
        "recipe_name": recipe["name"],
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "meal_type": 1,  # По умолчанию "Завтрак"
        "servings": 2,
        "add_to_shoppinglist": True,
    }


def generate_and_save():
    """Генерирует тестовые данные и сохраняет в JSON"""
    print("=== Генерация тестовых данных ===\n")

    # Инициализируем клиент
    client = TandoorAPIClient()

    if not client.test_connection():
        print("Ошибка: нет соединения с API")
        return

    # Загружаем URL рецептов
    urls = load_recipe_urls()
    print(f"Найдено {len(urls)} URL рецептов\n")

    if not urls:
        print("Нет URL для импорта")
        return

    # Импортируем рецепты
    recipes = import_recipes(client, urls)

    if not recipes:
        print("\nНе удалось импортировать рецепты")
        return

    # Создаём планы питания
    meal_plans = [
        build_meal_plan_payload(recipe, i)
        for i, recipe in enumerate(recipes)
    ]

    # Формируем выходные данные
    output = {
        "generated_at": date.today().isoformat(),
        "recipes": recipes,
        "meal_plans": meal_plans,
    }

    # Сохраняем в файл
    DATA_DIR.mkdir(exist_ok=True)
    with open(GENERATED_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\n✓ Данные сохранены в {GENERATED_FILE}")
    print(f"  Рецептов: {len(recipes)}")
    print(f"  Планов: {len(meal_plans)}")


if __name__ == "__main__":
    generate_and_save()