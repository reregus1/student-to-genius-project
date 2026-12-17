import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.student import Student

DAYS_OF_WEEK = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб"]
TIME_SLOTS = [
    "09:00–10:30",
    "10:45–12:15",
    "13:00–14:30",
    "14:45–16:15",
    "16:30–18:00"
]

# Двумерный массив (матрица 6x5) расписания на неделю:
# 0 — свободное окно, строка — занятие по расписанию
WEEKLY_SCHEDULE_MATRIX = [
    ["Матанализ",      "Алгоритмы",       0,               "Английский яз.", 0],                # Пн
    [0,                "Python и ООП",    "Базы данных",   0,                0],                # Вт
    ["Линейная алг.",  0,                 "Сети и ОС",     "Физкультура",    0],                # Ср
    [0,                0,                 "Машинное обуч.", "Проектный сем.", 0],                # Чт
    ["Философия",      "Алгоритмы (лаб)", 0,               0,                "Кураторский час"],# Пт
    [0,                "Практикум UX",    0,               0,                0]                 # Сб
]


def print_schedule_matrix(matrix: list, days: list = DAYS_OF_WEEK, slots: list = TIME_SLOTS) -> None:
    """Выводит двумерную матрицу расписания на неделю в виде таблицы."""
    print("📅 === МАТРИЦА РАСПИСАНИЯ НА НЕДЕЛЮ (6×5) ===")
    header = f"{'День':<5} | " + " | ".join([f"{s:<16}" for s in slots])
    print(header)
    print("-" * len(header))

    for day_idx, row in enumerate(matrix):
        cells = []
        for cell in row:
            label = "[ СВОБОДНО ]" if cell == 0 else str(cell)
            cells.append(f"{label:<16}")
        print(f"{days[day_idx]:<5} | " + " | ".join(cells))


def find_free_windows(
    matrix: list,
    days: list = DAYS_OF_WEEK,
    slots: list = TIME_SLOTS,
    hours_per_window: int = 2
) -> list:
    """Находит все 'свободные окна' (0) в двумерной матрице расписания для самообразования (Задание 25)."""
    free_windows = []

    for row_idx in range(len(matrix)):
        for col_idx in range(len(matrix[row_idx])):
            if matrix[row_idx][col_idx] == 0:
                free_windows.append({
                    "day": days[row_idx],
                    "slot_index": col_idx + 1,
                    "time": slots[col_idx],
                    "hours": hours_per_window
                })

    total_hours = sum(w["hours"] for w in free_windows)
    print(f"\n🔍 Найдено свободных окон для самообразования: {len(free_windows)} (всего ~{total_hours} уч. часов в неделю):")

    # Группируем вывод по дням недели для удобства чтения
    by_day = {d: [] for d in days}
    for w in free_windows:
        by_day[w["day"]].append(f"пара #{w['slot_index']} ({w['time']})")

    for d in days:
        if by_day[d]:
            print(f"   • {d}: {', '.join(by_day[d])}")
        else:
            print(f"   • {d}: свободных окон нет")

    return free_windows


if __name__ == "__main__":
    print_schedule_matrix(WEEKLY_SCHEDULE_MATRIX)
    windows = find_free_windows(WEEKLY_SCHEDULE_MATRIX, hours_per_window=2)
    available_hours = sum(w["hours"] for w in windows)

    # Применяем найденные свободные часы к профилю студента
    student = Student.load_from_json("data/student_profile.json")
    student.add_diary_entry(f"Анализ расписания: найдено {len(windows)} свободных окон ({available_hours} ч./нед.)")
    student.save_to_json("data/student_profile.json")
