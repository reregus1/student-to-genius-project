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
    "Регулярные выражения": 62,
    "Сложность алгоритмов (Big O)": 75,
    "Алгоритмы сортировки и поиска": 78,
    "Рекурсия и динамическое программирование": 68,
    "Графы и деревья": 60,
    "Git и контроль версий": 85,
    "SQL и реляционные базы данных": 70,
    "Библиотека NumPy и матрицы": 76,
    "Анализ данных в Pandas": 74,
    "Визуализация в Matplotlib": 82,
    "Линейная алгебра и статистика": 65,
    "Основы машинного обучения": 45,
    "Сетевые запросы и REST API": 72
}


class GeniusArsenal:
    def __init__(self, knowledge_base: dict = None):
        self.knowledge_base = (knowledge_base or DEFAULT_KNOWLEDGE_BASE).copy()

    def show_knowledge_base(self):
        """Выводит словарь Базы знаний из 20 тем в виде отформатированной таблицы."""
        border = "═" * 64
        print(f"╔{border}╗")
        print(f"║ {f'БАЗА ЗНАНИЙ СТУДЕНТА ({len(self.knowledge_base)} ТЕМ)':^62} ║")
        print(f"╠{border}╣")
        for idx, (topic, mastery) in enumerate(self.knowledge_base.items(), 1):
            bar_len = mastery // 10
            bar = "█" * bar_len + "░" * (10 - bar_len)
            print(f"║ {idx:>2}. {topic:<41} [{bar}] {mastery:>3}% ║")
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
    arsenal = GeniusArsenal()
    arsenal.show_knowledge_base()
    arsenal.save_to_json("data/knowledge_base.json")

    student = Student.load_from_json("data/student_profile.json")
    student.add_diary_entry(f"Сформирована База знаний из {len(arsenal.knowledge_base)} тем (Задание 28)")
    student.save_to_json("data/student_profile.json")
