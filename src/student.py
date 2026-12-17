import json
import os
import random
import numpy as np
import matplotlib.pyplot as plt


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

    def plot_stats_radar(self, save_path: str = "assets/starting_stats.png"):
        """Строит лепестковую диаграмму характеристик строго в оттенках серого (grayscale)."""
        labels = list(self.stats.keys())
        values = list(self.stats.values())

        num_vars = len(labels)
        angles = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()

        values_closed = values + values[:1]
        angles_closed = angles + angles[:1]

        fig, ax = plt.subplots(figsize=(6, 6), subplot_kw=dict(polar=True), facecolor="#FFFFFF")
        ax.set_facecolor("#F7F7F7")

        ax.plot(angles_closed, values_closed, color="#1A1A1A", linewidth=2.2, linestyle="-", marker="o", markersize=6)
        ax.fill(angles_closed, values_closed, color="#7A7A7A", alpha=0.35)

        ax.set_theta_offset(np.pi / 2)
        ax.set_theta_direction(-1)
        ax.set_thetagrids(np.degrees(angles), [f"{lbl}\n({val})" for lbl, val in zip(labels, values)], fontsize=11, color="#111111", fontweight="bold")

        max_val = max(values) + 4
        ax.set_ylim(0, max_val)
        ax.yaxis.grid(True, color="#BDBDBD", linestyle="--", linewidth=0.8)
        ax.xaxis.grid(True, color="#9E9E9E", linestyle="-", linewidth=0.8)
        ax.spines["polar"].set_color("#424242")
        ax.tick_params(axis="y", colors="#555555", labelsize=9)

        plt.title(f"Стартовые характеристики: {self.name} (Ур. {self.level})", size=13, color="#111111", fontweight="bold", pad=20)
        plt.tight_layout()
        plt.savefig(save_path, dpi=150, facecolor="#FFFFFF")
        plt.close(fig)
        print(f"📊 Лепестковая диаграмма (grayscale) сохранена в {save_path}")

    def save_to_json(self, filepath: str = "data/student_profile.json"):
        """Сохраняет профиль студента в JSON-файл."""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        data = {
            "name": self.name,
            "age": self.age,
            "level": self.level,
            "xp": self.xp,
            "talent": self.talent,
            "stats": self.stats
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        print(f"💾 Профиль сохранён в файл: {filepath}")

    @classmethod
    def load_from_json(cls, filepath: str = "data/student_profile.json") -> "Student":
        """Загружает профиль студента из JSON-файла и возвращает объект Student."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Файл сохранения не найден: {filepath}")

        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        student = cls(
            name=data["name"],
            age=data["age"],
            intelligence=data["stats"]["Интеллект"],
            creativity=data["stats"]["Креативность"],
            perseverance=data["stats"]["Упорство"]
        )
        student.level = data.get("level", 1)
        student.xp = data.get("xp", 0)
        student.talent = data.get("talent", "Не определён")
        print(f"📂 Профиль успешно загружен из файла: {filepath}")
        return student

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
    student.save_to_json("data/student_profile.json")

    print("\n--- Проверка загрузки профиля из JSON ---")
    loaded_student = Student.load_from_json("data/student_profile.json")
    loaded_student.show_profile()
