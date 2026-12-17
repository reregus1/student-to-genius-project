import json
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.student import Student

# База знаний: словарь из 20 тем и уровней владения (0–100) (Задание 28)
DEFAULT_KNOWLEDGE_BASE = {
    "Переменные и типы данных": 95,
    "Условные операторы и циклы": 92,
    "Функции и область видимости": 88,
    "Списки, кортежи и словари": 90,
    "Обработка исключений (try/except)": 84,
    "Работа с файлами (JSON, CSV)": 86,
    "Объектно-ориентированное программирование": 80,
    "Регулярные выражения": 42,
    "Сложность алгоритмов (Big O)": 75,
    "Алгоритмы сортировки и поиска": 78,
    "Рекурсия и динамическое программирование": 48,
    "Графы и деревья": 35,
    "Git и контроль версий": 85,
    "SQL и реляционные базы данных": 70,
    "Библиотека NumPy и матрицы": 76,
    "Анализ данных в Pandas": 74,
    "Визуализация в Matplotlib": 82,
    "Линейная алгебра и статистика": 65,
    "Основы машинного обучения": 28,
    "Сетевые запросы и REST API": 72
}


def selection_sort_skills(items: list, descending: bool = True) -> list:
    """Сортировка выбором (Selection Sort) списка кортежей (название, уровень) без sort() (Задание 30)."""
    arr = list(items)
    n = len(arr)

    for i in range(n - 1):
        target_idx = i
        for j in range(i + 1, n):
            if descending:
                if arr[j][1] > arr[target_idx][1]:
                    target_idx = j
            else:
                if arr[j][1] < arr[target_idx][1]:
                    target_idx = j

        if target_idx != i:
            arr[i], arr[target_idx] = arr[target_idx], arr[i]

    return arr


def find_knowledge_gaps(knowledge_base: dict, threshold: int = 50) -> list:
    """Находит темы с уровнем владения ниже threshold и возвращает отсортированный список пробелов (Задание 29)."""
    raw_gaps = [
        (topic, mastery)
        for topic, mastery in knowledge_base.items()
        if mastery < threshold
    ]
    return selection_sort_skills(raw_gaps, descending=False)


def binary_search_topic(sorted_items: list, target_topic: str) -> tuple:
    """Бинарный поиск темы в отсортированном по алфавиту списке [(тема, уровень), ...] (Задание 31)."""
    left = 0
    right = len(sorted_items) - 1
    steps = 0
    target_lower = target_topic.strip().lower()

    while left <= right:
        steps += 1
        mid = (left + right) // 2
        mid_topic, mid_mastery = sorted_items[mid]
        mid_lower = mid_topic.lower()

        if mid_lower == target_lower:
            return mid, mid_topic, mid_mastery, steps
        elif mid_lower < target_lower:
            left = mid + 1
        else:
            right = mid - 1

    return -1, None, None, steps


class GeniusArsenal:
    def __init__(self, knowledge_base: dict = None):
        self.knowledge_base = (knowledge_base or DEFAULT_KNOWLEDGE_BASE).copy()

    def get_alphabetical_items(self) -> list:
        """Сортирует базу знаний по алфавиту и возвращает список кортежей (тема, уровень) (Задание 31)."""
        return sorted(self.knowledge_base.items(), key=lambda item: item[0].lower())

    def search_topic(self, target_topic: str) -> dict:
        """Выполняет бинарный поиск темы в отсортированной по алфавиту базе знаний (Задание 31)."""
        sorted_items = self.get_alphabetical_items()
        idx, found_topic, mastery, steps = binary_search_topic(sorted_items, target_topic)

        if idx != -1:
            print(
                f"🔎 Бинарный поиск: тема «{found_topic}» найдена на позиции #{idx + 1} "
                f"за {steps} шаг(ов) | Уровень владения: {mastery}%"
            )
            return {"found": True, "index": idx, "topic": found_topic, "mastery": mastery, "steps": steps}
        else:
            print(f"❌ Бинарный поиск: тема «{target_topic}» не найдена (выполнено шагов: {steps}).")
            return {"found": False, "index": -1, "topic": target_topic, "mastery": None, "steps": steps}

    def sort_skills_by_mastery(self, descending: bool = True) -> list:
        """Возвращает навыки из Базы знаний, отсортированные алгоритмом выбора (Задание 30)."""
        pairs = [(topic, mastery) for topic, mastery in self.knowledge_base.items()]
        return selection_sort_skills(pairs, descending=descending)

    def show_sorted_skills(self, descending: bool = True):
        """Выводит отсортированный рейтинг навыков по уровню владения."""
        sorted_list = self.sort_skills_by_mastery(descending=descending)
        order_label = "ПО УБЫВАНИЮ" if descending else "ПО ВОЗРАСТАНИЮ"
        border = "═" * 64
        print(f"\n╔{border}╗")
        print(f"║ {f'РЕЙТИНГ НАВЫКОВ — СОРТИРОВКА ВЫБОРОМ ({order_label})':^62} ║")
        print(f"╠{border}╣")
        for idx, (topic, mastery) in enumerate(sorted_list, 1):
            bar_len = mastery // 10
            bar = "█" * bar_len + "░" * (10 - bar_len)
            print(f"║ {idx:>2}. {topic:<41} [{bar}] {master:>3}% ║")
        print(f"╚{border}╝")
        return sorted_list

    def get_gaps(self, threshold: int = 50) -> list:
        """Возвращает отсортированный список тем-пробелов из текущей Базы знаний."""
        return find_knowledge_gaps(self.knowledge_base, threshold=threshold)

    def show_gaps(self, threshold: int = 50):
        """Выводит отсортированный список пробелов (уровень владения < 50)."""
        gaps = self.get_gaps(threshold=threshold)
        border = "═" * 64
        print(f"\n╔{border}╗")
        print(f"║ {f'АЛГОРИТМ ПОИСКА ПРОБЕЛОВ (ВЛАДЕНИЕ < {threshold}%)':^62} ║")
        print(f"╠{border}╣")
        if not gaps:
            print(f"║ {'Пробелов не обнаружено! Все темы изучены >= 50%.':<62} ║")
        else:
            for idx, (topic, mastery) in enumerate(gaps, 1):
                bar_len = mastery // 10
                bar = "█" * bar_len + "░" * (10 - bar_len)
                print(f"║ {idx:>2}. {topic:<41} [{bar}] {master:>3}% ║")
        print(f"╚{border}╝")
        return gaps

    def show_knowledge_base(self):
        """Выводит словарь Базы знаний из 20 тем в виде отформатированной таблицы."""
        border = "═" * 64
        print(f"╔{border}╗")
        print(f"║ {f'БАЗА ЗНАНИЙ СТУДЕНТА ({len(self.knowledge_base)} ТЕМ)':^62} ║")
        print(f"╠{border}╣")
        for idx, (topic, mastery) in enumerate(self.knowledge_base.items(), 1):
            bar_len = mastery // 10
            bar = "█" * bar_len + "░" * (10 - bar_len)
            print(f"║ {idx:>2}. {topic:<41} [{bar}] {master:>3}% ║")
        print(f"╠{border}╣")
        avg_mastery = sum(self.knowledge_base.values()) / len(self.knowledge_base)
        print(f"║ {'Средний уровень владения по всем темам:':<46} {avg_mastery:>14.1f}% ║")
        print(f"╚{border}╝")

    def save_to_json(self, filepath: str = "data/knowledge_base.json"):
        """Сохраняет Базу знаний в JSON-файл."""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.knowledge_base, f, ensure_ascii=False, indent=4)
        print(f"💾 База знаний ({len(self.knowledge_base)} тем) сохранена в {filepath}")

    @classmethod
    def load_from_json(cls, filepath: str = "data/knowledge_base.json") -> "GeniusArsenal":
        """Загружает Базу знаний из JSON-файла."""
        if not os.path.exists(filepath):
            return cls(DEFAULT_KNOWLEDGE_BASE)
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls(data)


if __name__ == "__main__":
    arsenal = GeniusArsenal.load_from_json("data/knowledge_base.json")
    alpha_items = arsenal.get_alphabetical_items()
    print("📚 База знаний (первые 5 тем по алфавиту):", [t for t, _ in alpha_items[:5]])

    print("\n--- Тест бинарного поиска (Задание 31) ---")
    arsenal.search_topic("Рекурсия и динамическое программирование")
    arsenal.search_topic("Графы и деревья")
    arsenal.search_topic("Квантовые вычисления")

    student = Student.load_from_json("data/student_profile.json")
    student.add_diary_entry("Реализована сортировка базы по алфавиту и бинарный поиск тем (Задание 31)")
    student.save_to_json("data/student_profile.json")
