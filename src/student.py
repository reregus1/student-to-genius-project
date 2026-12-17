class Student:
    def __init__(self, name: str, age: int, intelligence: int = 10, creativity: int = 10, perseverance: int = 10):
        self.name = name
        self.age = age
        self.level = 1
        self.xp = 0
        self.stats = {
            "Интеллект": intelligence,
            "Креативность": creativity,
            "Упорство": perseverance
        }

    def xp_to_next_level(self) -> int:
        return calculate_xp(self.level)

    def allocate_points(self, intelligence: int, creativity: int, perseverance: int, limit: int = 10) -> bool:
        """Распределяет стартовые очки по характеристикам с проверкой лимита (ветвления)."""
        total = intelligence + creativity + perseverance

        if intelligence < 0 or creativity < 0 or perseverance < 0:
            print("❌ Ошибка: нельзя начислять отрицательное количество очков!")
            return False
        elif total > limit:
            print(f"❌ Ошибка: превышен лимит очков! Вы пытаетесь распределить {total} из {limit}.")
            return False
        elif total < limit:
            remaining = limit - total
            self.stats["Интеллект"] += intelligence
            self.stats["Креативность"] += creativity
            self.stats["Упорство"] += perseverance
            print(f"⚠️ Очки распределены (+{intelligence}, +{creativity}, +{perseverance}), но осталось неиспользованных очков: {remaining}.")
            return True
        else:
            self.stats["Интеллект"] += intelligence
            self.stats["Креативность"] += creativity
            self.stats["Упорство"] += perseverance
            print(f"✅ Все {limit} стартовых очков успешно распределены: Интеллект +{intelligence}, Креативность +{creativity}, Упорство +{perseverance}.")
            return True

    def show_profile(self):
        border = "═" * 38
        print(f"╔{border}╗")
        print(f"║ {'ПРОФИЛЬ СТУДЕНТА':^36} ║")
        print(f"╠{border}╣")
        print(f"║ Имя:          {self.name:<22} ║")
        print(f"║ Возраст:      {self.age:<22} ║")
        print(f"║ Уровень:      {self.level:<22} ║")
        print(f"║ Опыт (XP):    {self.xp} / {self.xp_to_next_level():<16} ║")
        print(f"╠{border}╣")
        print(f"║ {'ХАРАКТЕРИСТИКИ':^36} ║")
        print(f"╠{border}╣")
        for stat_name, value in self.stats.items():
            print(f"║ {stat_name:<14} {value:>21} ║")
        print(f"╚{border}╝")


def calculate_xp(level: int) -> int:
    """Рассчитывает опыт для перехода на следующий уровень: XP = 100 * (уровень ^ 1.5)."""
    return round(100 * (level ** 1.5))


def show_xp_table(max_level: int = 10):
    """Выводит таблицу требуемого XP для уровней с 1 по max_level."""
    print("╔═════════╦════════════════════════╗")
    print("║ Уровень ║ Необходимо XP для апгр.║")
    print("╠═════════╬════════════════════════╣")
    for lvl in range(1, max_level + 1):
        xp_needed = calculate_xp(lvl)
        print(f"║ {lvl:^7} ║ {xp_needed:>22} ║")
    print("╚═════════╩════════════════════════╝")


def interactive_allocation(student: Student, limit: int = 10):
    """Интерактивное распределение стартовых очков через ввод с клавиатуры."""
    print(f"У вас есть {limit} стартовых очков.")
    intel = int(input("Сколько очков добавить в Интеллект? "))
    creat = int(input("Сколько очков добавить в Креативность? "))
    persev = int(input("Сколько очков добавить в Упорство? "))
    student.allocate_points(intel, creat, persev, limit=limit)


if __name__ == "__main__":
    student = Student(name="Алексей", age=19)
    print("--- Проверка ветвлений при распределении 10 очков ---")
    student.allocate_points(5, 4, 3)   # Сумма 12 > 10 (сработает ветка превышения лимита)
    student.allocate_points(-1, 6, 5)  # Отрицательное значение (сработает ветка ошибки)
    student.allocate_points(4, 3, 3)   # Сумма 10 == 10 (успешное распределение)
    print()
    student.show_profile()
