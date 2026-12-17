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

    def show_profile(self):
        border = "═" * 38
        print(f"╔{border}╗")
        print(f"║ {'ПРОФИЛЬ СТУДЕНТА':^36} ║")
        print(f"╠{border}╣")
        print(f"║ Имя:          {self.name:<22} ║")
        print(f"║ Возраст:      {self.age:<22} ║")
        print(f"║ Уровень:      {self.level:<22} ║")
        print(f"║ Опыт (XP):    {self.xp:<22} ║")
        print(f"╠{border}╣")
        print(f"║ {'ХАРАКТЕРИСТИКИ':^36} ║")
        print(f"╠{border}╣")
        for stat_name, value in self.stats.items():
            print(f"║ {stat_name:<14} {value:>21} ║")
        print(f"╚{border}╝")


if __name__ == "__main__":
    student = Student(name="Алексей", age=19, intelligence=12, creativity=15, perseverance=14)
    student.show_profile()
