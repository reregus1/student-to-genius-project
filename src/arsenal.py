import heapq
import json
import os
import sys
import matplotlib.pyplot as plt
import matplotlib.patches as patches

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.student import Student

# База знаний: словарь из 20 тем и уровней владения (0–100) (Задание 28)
DEFAULT_KNOWLEDGE_BASE = {
    "Переменные и типы данных": 95,
    "Условные операторы и циклы": 92,
    "Функции и область видимости": 88,
    "Списки, кортежи и словари": 90,
    "Обработка исключений (try/except)": 84,
    "Работа с файлами (JSON, CSV)": 86,
    "Объектно-ориентированное программирование": 80,
    "Регулярные выражения": 42,
    "Сложность алгоритмов (Big O)": 75,
    "Алгоритмы сортировки и поиска": 78,
    "Рекурсия и динамическое программирование": 48,
    "Графы и деревья": 35,
    "Git и контроль версий": 85,
    "SQL и реляционные базы данных": 70,
    "Библиотека NumPy и матрицы": 76,
    "Анализ данных в Pandas": 74,
    "Визуализация в Matplotlib": 82,
    "Линейная алгебра и статистика": 65,
    "Основы машинного обучения": 28,
    "Сетевые запросы и REST API": 72
}

# Словарь зависимостей навыков с финальной целью «Стать Гением» (Задания 32, 33)
SKILL_DEPENDENCIES = {
    "Переменные и типы данных": [],
    "Условные операторы и циклы": ["Переменные и типы данных"],
    "Функции и область видимости": ["Условные операторы и циклы"],
    "Списки, кортежи и словари": ["Условные операторы и циклы"],
    "Объектно-ориентированное программирование": ["Функции и область видимости", "Списки, кортежи и словари"],
    "Алгоритмы сортировки и поиска": ["Списки, кортежи и словари"],
    "Рекурсия и динамическое программирование": ["Функции и область видимости", "Алгоритмы сортировки и поиска"],
    "Графы и деревья": ["Алгоритмы сортировки и поиска", "Объектно-ориентированное программирование"],
    "Линейная алгебра и статистика": [],
    "Библиотека NumPy и матрицы": ["Списки, кортежи и словари", "Линейная алгебра и статистика"],
    "Анализ данных в Pandas": ["Библиотека NumPy и матрицы"],
    "Основы машинного обучения": ["Линейная алгебра и статистика", "Анализ данных в Pandas", "Графы и деревья"],
    "Стать Гением": [
        "Рекурсия и динамическое программирование",
        "Графы и деревья",
        "Основы машинного обучения"
    ]
}


def selection_sort_skills(items: list, descending: bool = True) -> list:
    """Сортировка выбором (Selection Sort) списка кортежей (название, уровень) без sort() (Задание 30)."""
    arr = list(items)
    n = len(arr)

    for i in range(n - 1):
        target_idx = i
        for j in range(i + 1, n):
            if descending:
                if arr[j][1] > arr[target_idx][1]:
                    target_idx = j
            else:
                if arr[j][1] < arr[target_idx][1]:
                    target_idx = j

        if target_idx != i:
            arr[i], arr[target_idx] = arr[target_idx], arr[i]

    return arr


def find_knowledge_gaps(knowledge_base: dict, threshold: int = 50) -> list:
    """Находит темы с уровнем владения ниже threshold и возвращает отсортированный список пробелов (Задание 29)."""
    raw_gaps = [
        (topic, mastery)
        for topic, mastery in knowledge_base.items()
        if mastery < threshold
    ]
    return selection_sort_skills(raw_gaps, descending=False)


def binary_search_topic(sorted_items: list, target_topic: str) -> tuple:
    """Бинарный поиск темы в отсортированном по алфавиту списке [(тема, уровень), ...] (Задание 31)."""
    left = 0
    right = len(sorted_items) - 1
    steps = 0
    target_lower = target_topic.strip().lower()

    while left <= right:
        steps += 1
        mid = (left + right) // 2
        mid_topic, mid_mastery = sorted_items[mid]
        mid_lower = mid_topic.lower()

        if mid_lower == target_lower:
            return mid, mid_topic, mid_mastery, steps
        elif mid_lower < target_lower:
            left = mid + 1
        else:
            right = mid - 1

    return -1, None, None, steps


def dijkstra_shortest_path(
    dependencies: dict,
    knowledge_base: dict,
    goal: str = "Стать Гением",
    mastered_threshold: int = 75
) -> dict:
    """Алгоритм Дейкстры: находит кратчайший путь (минимум шагов) от текущих знаний до цели (Задание 33)."""
    # Строим прямой граф переходов: базовый_навык -> список_следующих_навыков
    graph = {node: [] for node in dependencies}
    for target, prereqs in dependencies.items():
        for src in prereqs:
            if src not in graph:
                graph[src] = []
            graph[src].append(target)

    # Стартовые вершины — навыки, которыми студент уже уверенно владеет (>= mastered_threshold)
    mastered_nodes = [
        node for node in graph
        if knowledge_base.get(node, 0) >= mastered_threshold
    ]
    if not mastered_nodes:
        mastered_nodes = [node for node, prereqs in dependencies.items() if not prereqs]

    distances = {node: float("inf") for node in graph}
    previous = {node: None for node in graph}
    pq = []

    for start_node in mastered_nodes:
        distances[start_node] = 0
        heapq.heappush(pq, (0, start_node))

    while pq:
        current_dist, current_node = heapq.heappop(pq)

        if current_dist > distances[current_node]:
            continue

        if current_node == goal:
            break

        for neighbor in graph.get(current_node, []):
            # Если следующий узел уже освоен студентом, переход стоит 0 шагов, иначе 1 шаг изучения
            step_cost = 0 if knowledge_base.get(neighbor, 0) >= mastered_threshold else 1
            new_dist = current_dist + step_cost

            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                previous[neighbor] = current_node
                heapq.heappush(pq, (new_dist, neighbor))

    # Восстанавливаем кратчайший путь от освоенной базы до цели
    path = []
    curr = goal
    while curr is not None:
        path.append(curr)
        curr = previous[curr]
    path.reverse()

    return {
        "goal": goal,
        "steps": distances.get(goal, float("inf")),
        "path": path,
        "mastered_count": len(mastered_nodes)
    }


def plot_skill_dependencies(
    dependencies: dict = None,
    knowledge_base: dict = None,
    save_path: str = "assets/skill_dependencies.png"
) -> None:
    """Визуализирует словарь зависимостей навыков как направленный граф в grayscale (Задание 32)."""
    deps = dependencies or SKILL_DEPENDENCIES
    kb = knowledge_base or DEFAULT_KNOWLEDGE_BASE

    node_positions = {
        "Переменные и типы данных": (0.09, 0.72, "Переменные\nи типы"),
        "Линейная алгебра и статистика": (0.09, 0.22, "Линейная\nалгебра"),
        "Условные операторы и циклы": (0.28, 0.72, "Условия\nи циклы"),
        "Функции и область видимости": (0.47, 0.86, "Функции\nи области"),
        "Списки, кортежи и словари": (0.47, 0.56, "Списки и\nсловари"),
        "Объектно-ориентированное программирование": (0.68, 0.86, "ООП\nв Python"),
        "Алгоритмы сортировки и поиска": (0.68, 0.63, "Сортировка\nи поиск"),
        "Библиотека NumPy и матрицы": (0.68, 0.34, "NumPy и\nматрицы"),
        "Рекурсия и динамическое программирование": (0.90, 0.88, "Рекурсия\nи ДП"),
        "Графы и деревья": (0.90, 0.64, "Графы и\nдеревья"),
        "Анализ данных в Pandas": (0.90, 0.40, "Анализ в\nPandas"),
        "Основы машинного обучения": (0.90, 0.16, "Машинное\nобучение")
    }

    fig, ax = plt.subplots(figsize=(13, 7.5), facecolor="#FFFFFF")
    ax.set_facecolor("#FAFAFA")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5, 0.96,
        "Направленный граф зависимостей навыков (Skill Dependencies — Grayscale)",
        ha="center", va="center", fontsize=13.5, fontweight="bold", color="#111111"
    )

    box_w, box_h = 0.145, 0.105

    for target, prereqs in deps.items():
        if target not in node_positions:
            continue
        tx, ty, _ = node_positions[target]
        for src in prereqs:
            if src not in node_positions:
                continue
            sx, sy, _ = node_positions[src]

            start_x = sx + box_w / 2 if abs(tx - sx) > 0.05 else sx
            end_x = tx - box_w / 2 if abs(tx - sx) > 0.05 else tx
            start_y = sy + (box_h / 2 if ty > sy and abs(tx - sx) <= 0.05 else (-box_h / 2 if ty < sy and abs(tx - sx) <= 0.05 else 0))
            end_y = ty - (box_h / 2 if ty > sy and abs(tx - sx) <= 0.05 else (-box_h / 2 if ty < sy and abs(tx - sx) <= 0.05 else 0))

            rad = 0.12 if abs(ty - sy) > 0.35 else 0.04
            ax.annotate(
                "",
                xy=(end_x, end_y),
                xytext=(start_x, start_y),
                arrowprops=dict(
                    arrowstyle="-|>",
                    color="#333333",
                    lw=1.5,
                    connectionstyle=f"arc3,rad={rad}",
                    shrinkA=2,
                    shrinkB=2
                ),
                zorder=2
            )

    for skill_full, (x, y, short_label) in node_positions.items():
        mastery = kb.get(skill_full, 0)
        if mastery >= 80:
            bg, fg, edge = "#262626", "#FFFFFF", "#000000"
        elif mastery >= 60:
            bg, fg, edge = "#7A7A7A", "#FFFFFF", "#222222"
        else:
            bg, fg, edge = "#E6E6E6", "#111111", "#444444"

        rect = patches.FancyBboxPatch(
            (x - box_w / 2, y - box_h / 2),
            box_w,
            box_h,
            boxstyle="round,pad=0.008,rounding_size=0.018",
            facecolor=bg,
            edgecolor=edge,
            linewidth=1.6,
            zorder=3
        )
        ax.add_patch(rect)
        ax.text(
            x, y,
            f"{short_label}\n({mastery}%)",
            ha="center", va="center",
            fontsize=8.8, fontweight="bold", color=fg, zorder=4
        )

    legend_items = [
        patches.Patch(facecolor="#262626", edgecolor="#000000", label="Освоено (≥ 80%)"),
        patches.Patch(facecolor="#7A7A7A", edgecolor="#222222", label="Средний уровень (60–79%)"),
        patches.Patch(facecolor="#E6E6E6", edgecolor="#444444", label="Требует изучения (< 60%)")
    ]
    ax.legend(
        handles=legend_items,
        loc="lower left",
        frameon=True,
        facecolor="#FFFFFF",
        edgecolor="#888888",
        fontsize=9.5
    )

    plt.tight_layout()
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    plt.savefig(save_path, dpi=150, facecolor="#FFFFFF")
    plt.close(fig)
    print(f"🕸️ Направленный граф зависимостей навыков (grayscale) сохранён в {save_path}")


class GeniusArsenal:
    def __init__(self, knowledge_base: dict = None, dependencies: dict = None) -> None:
        """Выполняет операцию `__init__`."""
        self.knowledge_base = (knowledge_base or DEFAULT_KNOWLEDGE_BASE).copy()
        self.dependencies = (dependencies or SKILL_DEPENDENCIES).copy()

    def find_shortest_path_to_genius(self, goal: str = "Стать Гением", mastered_threshold: int = 75) -> dict:
        """Находит кратчайший путь от текущих знаний студента до цели с помощью алгоритма Дейкстры (Задание 33)."""
        res = dijkstra_shortest_path(
            self.dependencies,
            self.knowledge_base,
            goal=goal,
            mastered_threshold=mastered_threshold
        )
        print(f"\n🧭 === АЛГОРИТМ ДЕЙКСТРЫ: КРАТЧАЙШИЙ ПУТЬ ДО ЦЕЛИ «{goal}» ===")
        print(f"📚 Освоенных базовых узлов (владение ≥ {mastered_threshold}%): {res['mastered_count']}")
        print(f"⚡ Минимальное количество шагов (новых этапов): {res['steps']}")
        print("🗺️ Оптимальный маршрут:")
        for idx, step_node in enumerate(res["path"]):
            if step_node == goal:
                status = "ФИНАЛЬНАЯ ЦЕЛЬ 🏆"
            else:
                m = self.knowledge_base.get(step_node, 0)
                status = f"уже освоено ({m}%)" if m >= mastered_threshold else f"изучить (сейчас {m}%)"
            prefix = "Старт:" if idx == 0 else f"Шаг {idx}:"
            print(f"   {prefix:<7} {step_node} [{status}]")
        return res

    def get_prerequisites(self, skill_name: str) -> list:
        """Возвращает список базовых навыков, необходимых для изучения skill_name."""
        return self.dependencies.get(skill_name, [])

    def get_alphabetical_items(self) -> list:
        """Сортирует базу знаний по алфавиту и возвращает список кортежей (тема, уровень) (Задание 31)."""
        return sorted(self.knowledge_base.items(), key=lambda item: item[0].lower())

    def search_topic(self, target_topic: str) -> dict:
        """Выполняет бинарный поиск темы в отсортированной по алфавиту базе знаний (Задание 31)."""
        sorted_items = self.get_alphabetical_items()
        idx, found_topic, mastery, steps = binary_search_topic(sorted_items, target_topic)

        if idx != -1:
            print(
                f"🔎 Бинарный поиск: тема «{found_topic}» найдена на позиции #{idx + 1} "
                f"за {steps} шаг(ов) | Уровень владения: {mastery}%"
            )
            return {"found": True, "index": idx, "topic": found_topic, "mastery": mastery, "steps": steps}
        else:
            print(f"❌ Бинарный поиск: тема «{target_topic}» не найдена (выполнено шагов: {steps}).")
            return {"found": False, "index": -1, "topic": target_topic, "mastery": None, "steps": steps}

    def sort_skills_by_mastery(self, descending: bool = True) -> list:
        """Возвращает навыки из Базы знаний, отсортированные алгоритмом выбора (Задание 30)."""
        pairs = [(topic, mastery) for topic, mastery in self.knowledge_base.items()]
        return selection_sort_skills(pairs, descending=descending)

    def get_gaps(self, threshold: int = 50) -> list:
        """Возвращает отсортированный список тем-пробелов из текущей Базы знаний."""
        return find_knowledge_gaps(self.knowledge_base, threshold=threshold)

    def save_to_json(self, filepath: str = "data/knowledge_base.json") -> None:
        """Сохраняет Базу знаний в JSON-файл."""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.knowledge_base, f, ensure_ascii=False, indent=4)
        print(f"💾 База знаний ({len(self.knowledge_base)} тем) сохранена в {filepath}")

    @classmethod
    def load_from_json(cls, filepath: str = "data/knowledge_base.json") -> "GeniusArsenal":
        """Загружает Базу знаний из JSON-файла."""
        if not os.path.exists(filepath):
            return cls(DEFAULT_KNOWLEDGE_BASE)
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls(data)


if __name__ == "__main__":
    arsenal = GeniusArsenal.load_from_json("data/knowledge_base.json")
    route = arsenal.find_shortest_path_to_genius(goal="Стать Гением", mastered_threshold=75)

    student = Student.load_from_json("data/student_profile.json")
    student.add_diary_entry(
        f"Алгоритм Дейкстры: найден путь до цели «Стать Гением» за {route['steps']} шагов ({' -> '.join(route['path'])})"
    )
    student.save_to_json("data/student_profile.json")
