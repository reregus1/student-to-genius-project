import json
import os
import random
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.student import Student
from src.arsenal import GeniusArsenal


PROJECT_TEMPLATES = {
    "Интеллект": [
        {
            "title": "Интеллектуальный движок рекомендаций и графового анализа знаний",
            "domain": "Алгоритмы и искусственный интеллект",
            "goal": "Построение оптимальных траекторий обучения на основе графов зависимостей"
        },
        {
            "title": "Автоматизированная система предиктивной аналитики успеваемости",
            "domain": "Анализ данных и машинное обучение",
            "goal": "Прогнозирование прогресса студентов по историческим метрикам"
        }
    ],
    "Креативность": [
        {
            "title": "Интерактивная RPG-платформа геймификации образования",
            "domain": "Геймдизайн и UX-инженерия",
            "goal": "Превращение учебного плана в квестовую систему с визуализацией прогресса"
        },
        {
            "title": "Генератор визуальных карт знаний и интерактивных симуляций",
            "domain": "Креативное программирование и визуализация",
            "goal": "Наглядное представление сложных алгоритмов в реальном времени"
        }
    ],
    "Упорство": [
        {
            "title": "Отказоустойчивый трекер привычек и планировщик глубокой работы",
            "domain": "Продуктивность и системная архитектура",
            "goal": "Оптимизация расписания и защита от выгорания при длительной подготовке"
        },
        {
            "title": "Автономный симулятор стресс-тестирования учебных стратегий",
            "domain": "Надёжные системы и симуляции",
            "goal": "Моделирование тысяч сценариев развития для поиска самой устойчивой стратегии"
        }
    ]
}


def generate_final_project(
    student: Student,
    arsenal: GeniusArsenal = None,
    save_path: str = "data/final_project.json"
) -> dict:
    """Генерирует идею Финального проекта на основе характеристик и изученных навыков (Задание 37)."""
    arsenal = arsenal or GeniusArsenal.load_from_json("data/knowledge_base.json")

    # 1. Определяем ведущую характеристику студента
    dominant_stat = max(student.stats.items(), key=lambda item: item[1])[0]
    dominant_val = student.stats[dominant_stat]

    # 2. Собираем стек из изученных навыков (skills == 100 или knowledge_base >= 75)
    mastered_skills = [name for name, pct in student.skills.items() if pct >= 75]
    strong_topics = [
        topic for topic, lvl in sorted(arsenal.knowledge_base.items(), key=lambda x: x[1], reverse=True)
        if lvl >= 75
    ]

    tech_stack = []
    for item in mastered_skills + strong_topics:
        if item not in tech_stack:
            tech_stack.append(item)
        if len(tech_stack) >= 5:
            break

    if not tech_stack:
        tech_stack = ["Python и ООП", "Работа с файлами (JSON, CSV)"]

    # 3. Выбираем шаблон проекта под ведущую характеристику и специализацию
    template = random.choice(PROJECT_TEMPLATES[dominant_stat])
    complexity = "Высокая (Уровень Гения)" if (student.level >= 5 and dominant_val >= 15) else "Средняя (Продвинутый курс)"

    project = {
        "student_name": student.name,
        "student_level": student.level,
        "specialization": student.specialization,
        "dominant_stat": f"{dominant_stat} ({dominant_val})",
        "title": template["title"],
        "domain": template["domain"],
        "goal": template["goal"],
        "tech_stack": tech_stack,
        "complexity": complexity,
        "xp_reward": 250,
        "status": "Сгенерирован (готов к защите)"
    }

    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    with open(save_path, "w", encoding="utf-8") as f:
        json.dump(project, f, ensure_ascii=False, indent=4)

    border = "═" * 68
    print(f"╔{border}╗")
    print(f"║ {'ГЕНЕРАТОР ФИНАЛЬНОГО ПРОЕКТА (ЗАДАНИЕ 37)':^66} ║")
    print(f"╠{border}╣")
    print(f"║ Студент:       {project['student_name']} (Ур. {project['student_level']}, {project['specialization']})".ljust(67) + "║")
    print(f"║ Ведущий стат:  {project['dominant_stat']:<51} ║")
    print(f"║ Направление:   {project['domain']:<51} ║")
    print(f"║ Сложность:     {project['complexity']:<51} ║")
    print(f"╠{border}╣")
    print(f"║ ТЕМА ПРОЕКТА:                                                      ║")
    print(f"║ • {project['title']:<64} ║")
    print(f"║ ЦЕЛЬ:                                                              ║")
    print(f"║ • {project['goal']:<64} ║")
    print(f"╠{border}╣")
    print(f"║ СТЕК ИЗ ИЗУЧЕННЫХ НАВЫКОВ:                                         ║")
    for tech in project["tech_stack"]:
        print(f"║   ✓ {tech:<62} ║")
    print(f"╚{border}╝")
    print(f"💾 Идея финального проекта сохранена в {save_path}")

    return project


if __name__ == "__main__":
    student = Student.load_from_json("data/student_profile.json")
    arsenal = GeniusArsenal.load_from_json("data/knowledge_base.json")
    project_idea = generate_final_project(student, arsenal)

    student.add_diary_entry(f"Сгенерирована тема Финального проекта: «{project_idea['title']}»")
    student.save_to_json("data/student_profile.json")
