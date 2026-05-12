import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from pages.base_page import BasePage
import time


class MealPlanForm(BasePage):
    """
    Компонент формы создания/редактирования плана питания
    Локаторы основаны на реальной HTML-структуре
    """

    # Диалог формы
    _DIALOG = (By.CSS_SELECTOR, "div.v-overlay--active div.v-dialog")

    # === ТОЧНЫЕ ЛОКАТОРЫ ИЗ HTML ===

    # Поле "Рецепт" - точный локатор из предоставленного HTML
    # Универсальный локатор для поля рецепта (русский или английский)
    _RECIPE_INPUT = (By.CSS_SELECTOR,
                     "input.multiselect-search[aria-placeholder='Рецепт'], "
                     "input.multiselect-search[aria-placeholder='Recipe']")

    # Поле "Заголовок"
    _TITLE_INPUT = (By.CSS_SELECTOR, "input.v-field__input[id*='input-v']")

    # Поле даты (диапазон дат)
    _DATE_INPUT = (By.CSS_SELECTOR, "div.v-field__input input[placeholder='dd.mm.yyyy']")

    # Селект типа питания
    # Универсальный локатор для типа питания
    _MEAL_TYPE_INPUT = (By.CSS_SELECTOR,
                        "input.multiselect-search[aria-placeholder='Тип питания'], "
                        "input.multiselect-search[aria-placeholder='Meal type']")
    _MEAL_TYPE_LABEL = (By.CSS_SELECTOR, ".multiselect-single-label-text")

    # Поле порций
    _SERVINGS_INPUT = (By.CSS_SELECTOR, "input.v-field__input[inputmode='decimal']")

    # Поле "Пользователь"
    _USER_INPUT = (By.CSS_SELECTOR, "input.multiselect-tags-search[aria-placeholder='Пользователь']")

    # Поле "Заметка"
    _NOTE_TEXTAREA = (By.CSS_SELECTOR, "textarea.v-field__input[rows='3']")

    # Кнопки
    # Универсальный локатор для кнопки сохранения
    _SAVE_BUTTON = (By.XPATH,
                    "//button[contains(@class, 'v-btn') and (contains(., 'Создать') or contains(., 'Create'))]")
    # Универсальный локатор для кнопки отмены
    _CANCEL_BUTTON = (By.XPATH,
                      "//button[contains(@class, 'v-btn') and (contains(., 'Отмена') or contains(., 'Cancel'))]")

    # Кнопка закрытия (крестик) - точный локатор из HTML
    _CLOSE_BUTTON = (By.CSS_SELECTOR, ".v-card-title button.v-btn--icon i.fa-xmark")

    # Элементы выпадающего списка
    _DROPDOWN_OPTIONS = (By.CSS_SELECTOR, "#multiselect-options [role='option']")
    _DROPDOWN_OPTION = (By.CSS_SELECTOR, "[role='option']")

    @allure.step("Ожидаем загрузки формы")
    def wait_for_form_loaded(self, timeout: int = 10):
        """Ожидает появления поля рецепта (признак открытой формы)"""
        try:
            # Ждём появления поля рецепта
            self.wait.until(EC.presence_of_element_located(self._RECIPE_INPUT))
            print("[MealPlanForm] ✅ Форма загружена (поле рецепта найдено)")
            self.take_screenshot("form_loaded")
            return True
        except Exception as e:
            print(f"[MealPlanForm] ❌ Форма не загрузилась: {e}")
            self.take_screenshot("form_not_loaded")
            return False

    def is_form_visible(self) -> bool:
        """Проверяет, видна ли форма по наличию поля рецепта"""
        try:
            # Проверяем наличие поля рецепта
            recipe_field = self.driver.find_element(*self._RECIPE_INPUT)
            if recipe_field and recipe_field.is_displayed():
                print("[MealPlanForm] ✅ Форма видна (поле рецепта найдено)")
                return True
            print("[MealPlanForm] ❌ Поле рецепта не видно")
            return False
        except Exception as e:
            print(f"[MealPlanForm] ❌ Поле рецепта не найдено: {e}")
            return False

    @allure.step("Заполняем тип питания: {meal_type}")
    def set_meal_type(self, meal_type: str):
        """Выбирает тип питания"""
        try:
            # Находим поле типа питания
            meal_type_field = self.find_clickable(self._MEAL_TYPE_INPUT)
            meal_type_field.click()
            time.sleep(0.5)

            # Очищаем и вводим текст
            meal_type_field.clear()
            meal_type_field.send_keys(meal_type)
            print(f"[MealPlanForm] Введен текст: {meal_type}")

            time.sleep(1)

            # Выбираем первый элемент из выпадающего списка
            try:
                options = self.driver.find_elements(*self._DROPDOWN_OPTION)
                visible_options = [opt for opt in options if opt.is_displayed()]
                if visible_options:
                    visible_options[0].click()
                    print(f"[MealPlanForm] Тип питания '{meal_type}' выбран из списка")
                else:
                    meal_type_field.send_keys(Keys.ENTER)
                    print(f"[MealPlanForm] Тип питания '{meal_type}' выбран через Enter")
            except:
                meal_type_field.send_keys(Keys.ENTER)
                print(f"[MealPlanForm] Тип питания '{meal_type}' выбран через Enter")

            self.take_screenshot("meal_type_selected")

        except Exception as e:
            print(f"[MealPlanForm] Ошибка при выборе типа питания: {e}")
            self.take_screenshot("meal_type_error")
            raise

    @allure.step("Выбираем рецепт: {recipe_name}")
    def set_recipe(self, recipe_name: str):
        """Выбирает рецепт"""
        try:
            recipe_field = self.find_clickable(self._RECIPE_INPUT)
            recipe_field.click()
            recipe_field.clear()
            print("[MealPlanForm] Поле рецепта открыто")

            recipe_field.send_keys(recipe_name)
            print(f"[MealPlanForm] Введен текст: {recipe_name}")

            time.sleep(1.5)

            try:
                options = self.driver.find_elements(*self._DROPDOWN_OPTION)
                visible_options = [opt for opt in options if opt.is_displayed()]

                if visible_options:
                    found = False
                    for opt in visible_options:
                        opt_text = opt.text.strip()
                        if recipe_name.lower() in opt_text.lower():
                            opt.click()
                            found = True
                            print(f"[MealPlanForm] Рецепт '{recipe_name}' найден и выбран")
                            break

                    if not found:
                        visible_options[0].click()
                        print(f"[MealPlanForm] Выбран первый рецепт из списка")
                else:
                    recipe_field.send_keys(Keys.ENTER)
                    print(f"[MealPlanForm] Рецепт выбран через Enter")

            except Exception as e:
                print(f"[MealPlanForm] Ошибка при выборе из списка: {e}")
                recipe_field.send_keys(Keys.ENTER)
                print(f"[MealPlanForm] Рецепт выбран через Enter")

            self.take_screenshot("recipe_selected")

        except Exception as e:
            print(f"[MealPlanForm] Ошибка при выборе рецепта: {e}")
            self.take_screenshot("recipe_error")
            raise

    @allure.step("Устанавливаем количество порций: {count}")
    def set_servings(self, count: int):
        """Устанавливает количество порций"""
        try:
            servings_field = self.find(self._SERVINGS_INPUT)
            servings_field.clear()

            # Заменяем точку на запятую для европейского формата
            count_str = str(count).replace('.', ',')
            servings_field.send_keys(count_str)
            print(f"[MealPlanForm] Порций установлено: {count_str}")

        except Exception as e:
            print(f"[MealPlanForm] Ошибка при установке порций: {e}")
            raise

    @allure.step("Устанавливаем заголовок")
    def set_title(self, title: str = ""):
        """Устанавливает заголовок плана (опционально)"""
        try:
            title_field = self.find(self._TITLE_INPUT)
            title_field.clear()
            if title:
                title_field.send_keys(title)
                print(f"[MealPlanForm] Заголовок установлен: {title}")
        except:
            pass

    @allure.step("Устанавливаем заметку")
    def set_note(self, note: str = ""):
        """Устанавливает заметку к плану (опционально)"""
        try:
            note_field = self.find(self._NOTE_TEXTAREA)
            note_field.clear()
            if note:
                note_field.send_keys(note)
                print(f"[MealPlanForm] Заметка установлена")
        except:
            pass

    @allure.step("Сохраняем форму")
    def save(self):
        """Сохраняет форму и сразу закрывает её"""
        try:
            save_button = self.find_clickable(self._SAVE_BUTTON)
            save_button.click()
            print("[MealPlanForm] Кнопка 'Создать' нажата")

            # Небольшая пауза для сохранения
            time.sleep(1)

            # Сразу закрываем форму крестиком
            self.close_form()

        except Exception as e:
            print(f"[MealPlanForm] Ошибка при сохранении: {e}")
            self.take_screenshot("save_error")
            raise

        except Exception as e:
            print(f"[MealPlanForm] Ошибка при сохранении: {e}")
            self.take_screenshot("save_error")
            raise

    @allure.step("Закрываем форму крестиком")
    def close_form(self):
        """Закрывает форму кликом по крестику"""
        try:
            close_button = self.find_clickable(self._CLOSE_BUTTON)
            close_button.click()
            print("[MealPlanForm] Форма закрыта крестиком")
            self.wait.until(EC.invisibility_of_element_located(self._DIALOG))
        except Exception as e:
            print(f"[MealPlanForm] Не удалось закрыть форму: {e}")
            # Пробуем Escape
            try:
                from selenium.webdriver.common.keys import Keys
                self.driver.find_element(By.CSS_SELECTOR, "body").send_keys(Keys.ESCAPE)
                print("[MealPlanForm] Форма закрыта через Escape")
            except:
                pass

    @allure.step("Отменяем создание")
    def cancel(self):
        """Отменяет создание плана"""
        try:
            cancel_button = self.find_clickable(self._CANCEL_BUTTON)
            cancel_button.click()
            self.wait.until(EC.invisibility_of_element_located(self._DIALOG))
            print("[MealPlanForm] Создание отменено")
        except Exception as e:
            print(f"[MealPlanForm] Ошибка при отмене: {e}")
            self.close_form()

    @allure.step("Отмечаем 'Добавить в список покупок'")
    def check_add_to_shopping(self, check: bool = True):
        """Отмечает чекбокс добавления в список покупок"""
        try:
            # Ищем чекбокс по label
            try:
                # Пробуем найти по тексту label
                label = self.driver.find_element(By.XPATH,
                                                 "//label[contains(text(), 'Добавить в лист покупок') or "
                                                 "contains(text(), 'Add to shopping list')]")
                checkbox_id = label.get_attribute("for")

                # Находим чекбокс по ID
                checkbox = self.driver.find_element(By.CSS_SELECTOR, f"input#{checkbox_id}")
                print(f"[MealPlanForm] Найден чекбокс с ID: {checkbox_id}")
            except:
                # Если не нашли через label, ищем по другим селекторам
                checkbox = self.driver.find_element(By.CSS_SELECTOR,
                                                    "input[type='checkbox'][aria-label*='Добавить'], "
                                                    "input[type='checkbox'][aria-label*='Add to shopping list']")
                print("[MealPlanForm] Найден чекбокс по aria-label")

            if checkbox.is_selected() != check:
                # Кликаем по label для лучшей кликабельности
                if 'label' in locals() and label:
                    label.click()
                    print(f"[MealPlanForm] Чекбокс {'отмечен' if check else 'снят'} через label")
                else:
                    checkbox.click()
                    print(f"[MealPlanForm] Чекбокс {'отмечен' if check else 'снят'} через checkbox")
            else:
                print(f"[MealPlanForm] Чекбокс уже в нужном состоянии")

        except Exception as e:
            print(f"[MealPlanForm] Ошибка при работе с чекбоксом: {e}")
            # Не прерываем тест, если чекбокс не найден
            self.take_screenshot("checkbox_error")