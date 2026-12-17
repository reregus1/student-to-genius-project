def mark_task_done(task_num: int, readme_path: str = "README.md"):
    with open(readme_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    target = f"| {task_num} |"
    updated = False
    for i, line in enumerate(lines):
        if line.startswith(target):
            lines[i] = line.replace("⬜", "✅")
            updated = True
            break

    if updated:
        with open(readme_path, "w", encoding="utf-8") as f:
            f.writelines(lines)
        print(f"✅ Чеклист в README.md обновлён: Задание {task_num} отмечено!")
    else:
        print(f"⚠️ Строка для Задания {task_num} не найдена.")

if __name__ == "__main__":
    mark_task_done(1)
