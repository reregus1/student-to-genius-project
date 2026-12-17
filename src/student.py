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


if __name__ == "__main__":
    student = Student(name="Алексей", age=19, intelligence=12, creativity=15, perseverance=14)
    student.show_profile()
    print("\nТаблица опыта (уровни 1–10):")
    show_xp_table(10)
