import json
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.student import Student


class Tool:
    """Класс 'Инструмент' (Ноутбук, Книга, Доступ в интернет и др.) (Задание 34)."""

    def __init__(
        self,
        name: str,
        description: str,
        stat_name: str = "Интеллект",
        stat_bonus: int = 1,
        xp_bonus: int = 25,
        durability: int = 5
    ):
        self.name = name
        self.description = description
        self.stat_name = stat_name
        self.stat_bonus = stat_bonus
        self.xp_bonus = xp_bonus
        self.durability = durability

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "description": self.description,
            "stat_name": self.stat_name,
            "stat_bonus": self.stat_bonus,
            "xp_bonus": self.xp_bonus,
            "durability": self.durability
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Tool":
        return cls(
            name=data["name"],
            description=data["description"],
            stat_name=data.get("stat_name", "Интеллект"),
            stat_bonus=data.get("stat_bonus", 1),
            xp_bonus=data.get("xp_bonus", 25),
            durability=data.get("durability", 5)
        )


class Inventory:
    """Инвентарь инструментов с методами добавления, удаления и использования предметов (Задание 34)."""

    def __init__(self, items: list = None):
        self.items = list(items) if items else []

    def add_item(self, tool: Tool):
        """Добавляет инструмент в инвентарь."""
        self.items.append(tool)
        print(f"🎒 В инвентарь добавлен предмет: «{tool.name}» ({tool.description}, прочность: {tool.durability})")

    def remove_item(self, tool_name: str) -> bool:
        """Удаляет инструмент из инвентаря по названию."""
        for idx, item in enumerate(self.items):
            if item.name.lower() == tool_name.strip().lower():
                removed = self.items.pop(idx)
                print(f"🗑️ Предмет «{removed.name}» удалён из инвентаря.")
                return True
        print(f"⚠️ Предмет «{tool_name}» не найден в инвентаре.")
        return False

    def use_item(self, tool_name: str, student: Student) -> bool:
        """Использует инструмент: даёт бонусы студенту, тратит прочность и удаляет при поломке."""
        for idx, item in enumerate(self.items):
            if item.name.lower() == tool_name.strip().lower():
                print(f"\n🛠️ Использование инструмента: «{item.name}»...")
                if item.stat_bonus != 0:
                    student._change_stat(item.stat_name, item.stat_bonus, reason=f"Инструмент «{item.name}»")
                    print(f"   📈 Характеристика «{item.stat_name}» +{item.stat_bonus} (теперь {student.stats[item.stat_name]})")
                if item.xp_bonus > 0:
                    student.gain_xp(item.xp_bonus, category=item.stat_name)

                item.durability -= 1
                student.update_statuses()
                student.check_achievements()
                student.add_diary_entry(f"Использован инструмент «{item.name}» (+{item.stat_bonus} {item.stat_name}, +{item.xp_bonus} XP)")

                if item.durability <= 0:
                    self.items.pop(idx)
                    print(f"💥 Ресурс инструмента «{item.name}» исчерпан — предмет удалён из инвентаря.")
                else:
                    print(f"   🔋 Осталось использований для «{item.name}»: {item.durability}")
                return True

        print(f"❌ Невозможно использовать: предмет «{tool_name}» отсутствует в инвентаре.")
        return False

    def show_inventory(self):
        """Выводит содержимое инвентаря в виде таблицы."""
        border = "═" * 68
        print(f"\n╔{border}╗")
        print(f"║ {f'ИНВЕНТАРЬ ИНСТРУМЕНТОВ ({len(self.items)} ПРЕДМ.)':^66} ║")
        print(f"╠{border}╣")
        if not self.items:
            print(f"║ {'Инвентарь пуст.':<66} ║")
        else:
            for idx, item in enumerate(self.items, 1):
                bonus_str = f"+{item.stat_bonus} {item.stat_name[:3]}., +{item.xp_bonus} XP"
                print(f"║ {idx}. {item.name:<24} | {bonus_str:<22} | Запас: {item.durability:<4} ║")
        print(f"╚{border}╝")

    def save_to_json(self, filepath: str = "data/inventory.json"):
        """Сохраняет инвентарь в JSON-файл."""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump([item.to_dict() for item in self.items], f, ensure_ascii=False, indent=4)
        print(f"💾 Инвентарь сохранён в {filepath}")

    @classmethod
    def load_from_json(cls, filepath: str = "data/inventory.json") -> "Inventory":
        """Загружает инвентарь из JSON-файла."""
        if not os.path.exists(filepath):
            return cls()
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls([Tool.from_dict(d) for d in data])


if __name__ == "__main__":
    student = Student.load_from_json("data/student_profile.json")
    inv = Inventory()

    # 1. Добавление предметов
    inv.add_item(Tool("Ноутбук", "Рабочая станция для кода и ML", "Интеллект", stat_bonus=2, xp_bonus=50, durability=10))
    inv.add_item(Tool("Книга по алгоритмам", "Классика структур данных", "Интеллект", stat_bonus=1, xp_bonus=35, durability=3))
    inv.add_item(Tool("Доступ в интернет", "Безлимитный доступ к документации", "Упорство", stat_bonus=1, xp_bonus=30, durability=8))
    inv.add_item(Tool("Черновик с заметками", "Одноразовый конспект перед зачётом", "Креативность", stat_bonus=1, xp_bonus=20, durability=1))
    inv.show_inventory()

    # 2. Использование предметов
    inv.use_item("Ноутбук", student)
    inv.use_item("Черновик с заметками", student)  # Прочность 1 -> 0, удалится автоматически

    # 3. Удаление предмета вручную
    inv.remove_item("Книга по алгоритмам")
    inv.show_inventory()

    inv.save_to_json("data/inventory.json")
    student.save_to_json("data/student_profile.json")
