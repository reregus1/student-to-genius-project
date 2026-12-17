"""Вспомогательные утилиты для управления прогрессом проекта в README.md."""

import re

def mark_task_done(task_number: int, readme_path: str = "README.md") -> bool:
    """Отмечает выполненное задание галочкой ✅ в таблице прогресса README.md.

    Args:
        task_number: Номер выполненного задания (от 1 до 45).
        readme_path: Путь к файлу README.md.

    Returns:
        True, если статус задания успешно обновлён, иначе False.
    """
    with open(readme_path, "r", encoding="utf-8") as f:
        content = f.read()

    pattern = rf"^(\|\s*{task_number}\s*\|[^\n]+\|)[^|\n]+(\|\s*)$"
    updated, count = re.subn(pattern, r"\1 ✅ Выполнено \2", content, flags=re.MULTILINE)

    if count > 0:
        with open(readme_path, "w", encoding="utf-8") as f:
            f.write(updated)
        print(f"✅ Задание {task_number} отмечено как выполненное в {readme_path}!")
        return True

    print(f"ℹ️ Задание {task_number} уже отмечено или не найдено.")
    return False
