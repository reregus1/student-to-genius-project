import json
import os
import sys
import matplotlib.pyplot as plt
import matplotlib.patches as patches

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.student import Student


class Tool:
    """Класс 'Инструмент' с размером в ячейках RPG-сетки (width x height) (Задания 34, 35)."""

    def __init__(
        self,
        name: str,
        description: str,
        stat_name: str = "Интеллект",
        stat_bonus: int = 1,
        xp_bonus: int = 25,
        durability: int = 5,
        width: int = 1,
        height: int = 1
    ) -> None:
        """Выполняет операцию `__init__`."""
        self.name = name
        self.description = description
        self.stat_name = stat_name
        self.stat_bonus = stat_bonus
        self.xp_bonus = xp_bonus
        self.durability = durability
        self.width = max(1, int(width))
        self.height = max(1, int(height))

    def to_dict(self) -> dict:
        """Выполняет операцию `to_dict`."""
        return {
            "name": self.name,
            "description": self.description,
            "stat_name": self.stat_name,
            "stat_bonus": self.stat_bonus,
            "xp_bonus": self.xp_bonus,
            "durability": self.durability,
            "width": self.width,
            "height": self.height
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Tool":
        """Выполняет операцию `from_dict`."""
        return cls(
            name=data["name"],
            description=data["description"],
            stat_name=data.get("stat_name", "Интеллект"),
            stat_bonus=data.get("stat_bonus", 1),
            xp_bonus=data.get("xp_bonus", 25),
            durability=data.get("durability", 5),
            width=data.get("width", 1),
            height=data.get("height", 1)
        )


class Inventory:
    """Инвентарь инструментов с RPG-сеткой и визуализацией в grayscale (Задания 34, 35)."""

    def __init__(self, items: list = None) -> None:
        """Выполняет операцию `__init__`."""
        self.items = list(items) if items else []

    def add_item(self, tool: Tool) -> None:
        """Добавляет инструмент в инвентарь."""
        self.items.append(tool)
        print(
            f"🎒 В инвентарь добавлен предмет: «{tool.name}» "
            f"[{tool.width}×{tool.height} яч.] (прочность: {tool.durability})"
        )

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
        """Использует инструмент: даёт бонусы студенту и тратит прочность."""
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
                student.add_diary_entry(
                    f"Использован инструмент «{item.name}» (+{item.stat_bonus} {item.stat_name}, +{item.xp_bonus} XP)"
                )

                if item.durability <= 0:
                    self.items.pop(idx)
                    print(f"💥 Ресурс инструмента «{item.name}» исчерпан — предмет удалён из инвентаря.")
                else:
                    print(f"   🔋 Осталось использований для «{item.name}»: {item.durability}")
                return True

        print(f"❌ Невозможно использовать: предмет «{tool_name}» отсутствует в инвентаре.")
        return False

    def plot_inventory_grid(
        self,
        rows: int = 4,
        cols: int = 6,
        save_path: str = "assets/inventory_grid.png"
    ) -> None:
        """Рисует RPG-сетку инвентаря (rows x cols) строго в оттенках серого (Задание 35)."""
        occupied = [[False] * cols for _ in range(rows)]
        placements = []

        # Размещаем предметы в первые подходящие свободные прямоугольники сетки
        for item in self.items:
            placed = False
            for r in range(rows - item.height + 1):
                for c in range(cols - item.width + 1):
                    can_place = all(
                        not occupied[r + dr][c + dc]
                        for dr in range(item.height)
                        for dc in range(item.width)
                    )
                    if can_place:
                        for dr in range(item.height):
                            for dc in range(item.width):
                                occupied[r + dr][c + dc] = True
                        placements.append((r, c, item))
                        placed = True
                        break
                if placed:
                    break

        used_cells = sum(sum(1 for cell in row if cell) for row in occupied)
        total_cells = rows * cols

        fig, ax = plt.subplots(figsize=(10, 6.6), facecolor="#FFFFFF")
        ax.set_facecolor("#F5F5F5")
        ax.set_xlim(0, cols)
        ax.set_ylim(0, rows)
        ax.set_aspect("equal")

        # Базовые пустые ячейки RPG-рюкзака
        for r in range(rows):
            for c in range(cols):
                y_bottom = rows - 1 - r
                slot = patches.Rectangle(
                    (c, y_bottom), 1, 1,
                    facecolor="#EFEFEF",
                    edgecolor="#B0B0B0",
                    linewidth=1.2,
                    linestyle="--",
                    zorder=1
                )
                ax.add_patch(slot)

        # Палитра оттенков серого для предметов разного типа
        gray_styles = [
            ("#242424", "#FFFFFF"),
            ("#525252", "#FFFFFF"),
            ("#858585", "#FFFFFF"),
            ("#BDBDBD", "#111111"),
            ("#DCDCDC", "#111111")
        ]

        for idx, (r, c, item) in enumerate(placements):
            bg_color, text_color = gray_styles[idx % len(gray_styles)]
            y_bottom = rows - r - item.height
            pad = 0.05

            item_box = patches.FancyBboxPatch(
                (c + pad, y_bottom + pad),
                item.width - 2 * pad,
                item.height - 2 * pad,
                boxstyle="round,pad=0.01,rounding_size=0.06",
                facecolor=bg_color,
                edgecolor="#111111",
                linewidth=2.0,
                zorder=3
            )
            ax.add_patch(item_box)

            center_x = c + item.width / 2
            center_y = y_bottom + item.height / 2
            label = (
                f"{item.name}\n"
                f"[{item.width}×{item.height}] | +{item.stat_bonus} {item.stat_name[:3]}.\n"
                f"Запас: {item.durability}"
            )
            ax.text(
                center_x,
                center_y,
                label,
                ha="center",
                va="center",
                color=text_color,
                fontsize=9.2,
                fontweight="bold",
                zorder=4
            )

        # Внешняя рамка инвентаря
        outer_border = patches.Rectangle(
            (0, 0), cols, rows,
            fill=False,
            edgecolor="#111111",
            linewidth=2.6,
            zorder=5
        )
        ax.add_patch(outer_border)

        ax.set_xticks([c + 0.5 for c in range(cols)])
        ax.set_xticklabels([f"Слот {c + 1}" for c in range(cols)], fontsize=9.5, fontweight="bold", color="#222222")
        ax.set_yticks([rows - 0.5 - r for r in range(rows)])
        ax.set_yticklabels([f"Ряд {r + 1}" for r in range(rows)], fontsize=9.5, fontweight="bold", color="#222222")
        ax.tick_params(length=0)

        for spine in ax.spines.values():
            spine.set_visible(False)

        ax.set_title(
            f"RPG-сетка инвентаря студента ({rows}×{cols} | Занято ячеек: {used_cells}/{total_cells}) — Grayscale",
            fontsize=13,
            fontweight="bold",
            color="#111111",
            pad=14
        )

        plt.tight_layout()
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=150, facecolor="#FFFFFF")
        plt.close(fig)
        print(f"🎒 Визуализация RPG-сетки инвентаря (grayscale) сохранена в {save_path}")

    def save_to_json(self, filepath: str = "data/inventory.json") -> None:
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
    inv = Inventory()
    inv.add_item(Tool("Ноутбук", "Рабочая станция для кода и ML", "Интеллект", stat_bonus=2, xp_bonus=50, durability=9, width=2, height=2))
    inv.add_item(Tool("Книга по алгоритмам", "Классика структур данных", "Интеллект", stat_bonus=1, xp_bonus=35, durability=3, width=1, height=2))
    inv.add_item(Tool("Доступ в интернет", "Безлимитный доступ к документации", "Упорство", stat_bonus=1, xp_bonus=30, durability=8, width=2, height=1))
    inv.add_item(Tool("Графический планшет", "Для прототипирования интерфейсов", "Креативность", stat_bonus=2, xp_bonus=40, durability=6, width=2, height=1))
    inv.add_item(Tool("Флешка с шпаргалками", "Быстрая справка по синтаксису", "Интеллект", stat_bonus=1, xp_bonus=15, durability=4, width=1, height=1))

    inv.save_to_json("data/inventory.json")
    inv.plot_inventory_grid(rows=4, cols=6, save_path="assets/inventory_grid.png")
