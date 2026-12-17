import random


class Student:
    def __init__(self, name: str, age: int, intelligence: int = 10, creativity: int = 10, perseverance: int = 10):
        self.name = name
        self.age = age
        self.level = 1
        self.xp = 0
        self.talent = "Не определён"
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
            print(f"⚠️ Очки распределены (+{intelligence}, +{creativity}, +{perseverance}), осталось: {remaining}.")
            return True
        else:
            self.stats["Интеллект"] += intelligence
            self.stats["Креативность"] += creativity
            self.stats["Упорство"] += perseverance
            print(f"✅ Все {limit} стартовых очков успешно распределены: Интеллект +{intelligence}, Креативность +{creativity}, Упорство +{perseverance}.")
            return True

    def apply_random_talent(self):
        """Генерирует случайный стартовый талант с помощью модуля random и начисляет бонус."""
        talents_pool = [
            ("Аналитический ум (+2 Интеллект)", {"Интеллект": 2}),
            ("Нестандартное мышление (+2 Креативность)", {"Креативность": 2}),
            ("Железная воля (+2 Упорство)", {"Упорство": 2}),
            ("Быстрая обучаемость (+1 Интеллект, +1 Упорство)", {"Интеллект": 1, "Упорство": 1}),
            ("Творческий прорыв (+1 Интеллект, +1 Креативность)", {"Интеллект": 1, "Креативность": 1}),
            ("Разносторонний студент (+1 ко всем)", {"Интеллект": 1, "Креативность": 1, "Упорство": 1}),
        ]

        talent_name, bonuses = random.choice(talents_pool)
        self.talent = talent_name

        for stat, bonus in bonuses.items():
            self.stats[stat] += bonus

        print(f"🎲 Выпал стартовый талант: {self.talent}!")

    def show_profile(self):
        border = "═" * 54
        print(f"╔{border}╗")
        print(f"║ {'ПРОФИЛЬ СТУДЕНТА':^52} ║")
        print(f"╠{border}╣")
        print(f"║ Имя:          {self.name:<38} ║")
        print(f"║ Возраст:      {self.age:<38} ║")
        print(f"║ Уровень:      {self.level:<38} ║")
        print(f"║ Опыт (XP):    {f'{self.xp} / {self.xp_to_next_level()}':<38} ║")
        print(f"║ Талант:       {self.talent:<38} ║")
        print(f"╠{border}╣")
        print(f"║ {'ХАРАКТЕРИСТИКИ':^52} ║")
        print(f"╠{border}╣")
        for stat_name, value in self.stats.items():
            print(f"║ {stat_name:<14} {value:>37} ║")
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
    student = Student(name="Алексей", age=19)
    student.allocate_points(4, 3, 3)
    student.apply_random_talent()
    print()
    student.show_profile()
