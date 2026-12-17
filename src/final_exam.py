import json
import os
import random
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.student import Student, safe_int_input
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

# Пул случайных вопросов экзаменационной комиссии (Задание 38)
DEFENSE_QUESTIONS = [
    {
        "question": "Вопрос от председателя комиссии: Как ваша система поведет себя при росте данных в 100 раз?",
        "options": [
            ("Опираюсь на асимптотику O(N log N) и индексацию структур данных", "Интеллект", 3),
            ("Сделаю наглядную пагинацию и прогрессивную загрузку интерфейса", "Креативность", 2),
            ("Добавлю стандартное кэширование результатов", "Интеллект", 1)
        ]
    },
    {
        "question": "Вопрос от эксперта по продукту: В чем главная уникальность вашего решения?",
        "options": [
            ("Нестандартная геймификация и адаптивная визуализация путей развития", "Креативность", 3),
            ("Строгая математическая модель оптимизации и графовые алгоритмы", "Интеллект", 3),
            ("Простой и понятный консольный интерфейс", "Креативность", 1)
        ]
    },
    {
        "question": "Вопрос от технического архитектора: Почему выбран именно этот стек технологий?",
        "options": [
            ("Он обеспечивает баланс скорости разработки, модульности и аналитики", "Интеллект", 3),
            ("Позволяет быстро прототипировать нестандартные визуальные сценарии", "Креативность", 2),
            ("Это самый популярный стек из учебника", "Интеллект", 1)
        ]
    },
    {
        "question": "Вопрос на стрессоустойчивость: Что делать, если пользователь введет некорректные данные?",
        "options": [
            ("Внедрена многоуровневая валидация try/except и дружелюбные подсказки UX", "Креативность", 3),
            ("Строгая типизация входных параметров и автоматическое логирование сбоев", "Интеллект", 3),
            ("Программа попросит перезапустить скрипт", "Интеллект", 1)
        ]
    },
    {
        "question": "Вопрос от приглашенного ментора: Как вы планируете развивать проект дальше?",
        "options": [
            ("Внедрю ML-модель персонализации и интерактивный веб-дашборд", "Креативность", 3),
            ("Оптимизирую ядро симуляций и добавлю распределенные вычисления", "Интеллект", 3),
            ("Добавлю еще пару новых достижений", "Креативность", 1)
        ]
    },
    {
        "question": "Вопрос по алгоритмам: Как вы обосновываете выбор алгоритма поиска пути?",
        "options": [
            ("Алгоритм Дейкстры гарантирует глобальный оптимум на взвешенном графе", "Интеллект", 3),
            ("Визуальный граф позволяет пользователю самому менять веса приоритетов", "Креативность", 2),
            ("Он быстрее полного перебора на больших списках", "Интеллект", 2)
        ]
    }
]


def generate_final_project(
    student: Student,
    arsenal: GeniusArsenal = None,
    save_path: str = "data/final_project.json"
) -> dict:
    """Генерирует идею Финального проекта на основе характеристик и изученных навыков (Задание 37)."""
    arsenal = arsenal or GeniusArsenal.load_from_json("data/knowledge_base.json")

    dominant_stat = max(student.stats.items(), key=lambda item: item[1])[0]
    dominant_val = student.stats[dominant_stat]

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

    return project


def defend_final_project(
    student: Student,
    project_path: str = "data/final_project.json",
    num_questions: int = 4,
    test_answers: list = None
) -> dict:
    """Мини-игра 'Защита проекта': успех зависит от Интеллекта и Креативности студента (Задание 38)."""
    if os.path.exists(project_path):
        with open(project_path, "r", encoding="utf-8") as f:
            project = json.load(f)
    else:
        project = generate_final_project(student, save_path=project_path)

    intel = student.stats.get("Интеллект", 10)
    creat = student.stats.get("Креативность", 10)

    # Базовый бонус подготовки от Интеллекта и Креативности
    stat_bonus_total = round((intel * 0.6 + creat * 0.6), 1)
    # Шанс убедить комиссию при ответе (зависит от суммы Интеллекта и Креативности, макс. 98%)
    base_success_chance = min(98, max(35, 30 + (intel + creat) * 2))

    border = "═" * 68
    print(f"\n╔{border}╗")
    print(f"║ {'МИНИ-ИГРА: ЗАЩИТА ФИНАЛЬНОГО ПРОЕКТА (ЗАДАНИЕ 38)':^66} ║")
    print(f"╠{border}╣")
    print(f"║ Тема: {project['title'][:60]:<60} ║")
    print(f"║ Показатели защиты: Интеллект = {intel}, Креативность = {creat}".ljust(67) + "║")
    print(f"║ Бонус статов: +{stat_bonus_total} баллов | Базовая уверенность: {base_success_chance}%".ljust(67) + "║")
    print(f"╚{border}╝")

    selected_questions = random.sample(DEFENSE_QUESTIONS, k=min(num_questions, len(DEFENSE_QUESTIONS)))
    answer_points = 0
    max_possible = num_questions * 5 + stat_bonus_total

    for idx, q_item in enumerate(selected_questions):
        print(f"\n🎤 [{idx + 1}/{num_questions}] {q_item['question']}")
        for opt_idx, (opt_text, focus_stat, base_pts) in enumerate(q_item["options"], 1):
            print(f"   {opt_idx}) {opt_text} [опора на: {focus_stat}]")

        if test_answers is not None and idx < len(test_answers):
            choice = test_answers[idx]
            print(f"Выбран ответ: {choice}")
        else:
            choice = safe_int_input("Ваш ответ комиссии (1-3): ", min_val=1, max_val=len(q_item["options"]))

        opt_text, focus_stat, base_pts = q_item["options"][choice - 1]
        # Профильный бонус, если выбранный ответ опирается на сильный стат студента (>= 14)
        stat_val = student.stats.get(focus_stat, 10)
        synergy_bonus = 2 if stat_val >= 16 else (1 if stat_val >= 12 else 0)
        round_score = base_pts + synergy_bonus
        answer_points += round_score

        print(f"   💬 Оценка раунда: +{round_score} балл(ов) (база {base_pts} + бонус «{focus_stat}» +{synergy_bonus})")

    total_score = round(answer_points + stat_bonus_total, 1)
    passing_threshold = round(max_possible * 0.65, 1)
    passed = total_score >= passing_threshold

    print(f"\n📊 === ИТОГИ ЗАЩИТЫ ПРОЕКТА ===")
    print(f"Набрано баллов: {total_score} / {max_possible} (проходной порог: {passing_threshold})")

    if passed:
        grade = "Отлично (5)" if total_score >= max_possible * 0.85 else "Хорошо (4)"
        project["status"] = f"Защищён ({grade})"
        project["defense_score"] = total_score
        print(f"🏆 ПОЗДРАВЛЯЕМ! Проект успешно защищён! Оценка комиссии: {grade}.")
        student.log_event(f"ЗАЩИТА ПРОЕКТА: Успешно ({grade}, {total_score}/{max_possible} баллов)")
        student.gain_xp(project.get("xp_reward", 250), category="Интеллект")
        student.add_diary_entry(f"Защищён Финальный проект «{project['title']}» — {grade} ({total_score} б.)")
    else:
        project["status"] = "Отправлен на доработку"
        project["defense_score"] = total_score
        print("⚠️ Комиссия отправила проект на доработку. Прокачайте Интеллект или Креативность и попробуйте снова!")
        student.log_event(f"ЗАЩИТА ПРОЕКТА: Не пройдена ({total_score}/{max_possible} баллов)")
        student.add_diary_entry(f"Попытка защиты проекта: {total_score}/{max_possible} б. (требуется доработка)")

    with open(project_path, "w", encoding="utf-8") as f:
        json.dump(project, f, ensure_ascii=False, indent=4)

    return {
        "passed": passed,
        "score": total_score,
        "max_score": max_possible,
        "threshold": passing_threshold,
        "status": project["status"]
    }




def calculate_genius_index(
    student: Student,
    arsenal: GeniusArsenal = None,
    save_report: bool = True
) -> dict:
    """Комплексная формула расчёта 'Индекса Гениальности' от 0 до 1000 (Задание 39)."""
    from src.student import ACHIEVEMENTS_LIST

    arsenal = arsenal or GeniusArsenal.load_from_json("data/knowledge_base.json")

    # 1. Блок характеристик (макс. 350 баллов)
    stats_sum = sum(student.stats.values())
    stats_score = min(350.0, (stats_sum / 90.0) * 350.0)
    if "Одаренный" in student.statuses:
        stats_score = min(350.0, stats_score + 30.0)
    if "Выгорание" in student.statuses:
        stats_score = max(0.0, stats_score - 40.0)

    # 2. Блок навыков и базы знаний (макс. 350 баллов)
    avg_skill = (sum(student.skills.values()) / len(student.skills)) if student.skills else 0.0
    avg_kb = (sum(arsenal.knowledge_base.values()) / len(arsenal.knowledge_base)) if arsenal.knowledge_base else 0.0
    combined_mastery = (avg_skill * 0.5 + avg_kb * 0.5) / 100.0
    skills_score = min(350.0, combined_mastery * 350.0)

    # 3. Блок достижений / ачивок (макс. 150 баллов)
    total_ach = max(1, len(ACHIEVEMENTS_LIST))
    unlocked_ach = len(student.achievements)
    ach_score = min(150.0, (unlocked_ach / total_ach) * 150.0)

    # 4. Блок уровня и скрытого потенциала (макс. 150 баллов)
    lvl_part = min(100.0, student.level * 10.0)
    pot_part = min(50.0, (student.genius_potential / 15.0) * 50.0)
    level_score = lvl_part + pot_part

    raw_index = stats_score + skills_score + ach_score + level_score
    genius_index = int(max(0, min(1000, round(raw_index))))

    if genius_index >= 850:
        rank = "Абсолютный Гений (Легенда факультета)"
    elif genius_index >= 700:
        rank = "Признанный Гений (Мастер алгоритмов и систем)"
    elif genius_index >= 500:
        rank = "Талантливый Инженер (Уверенный профессионал)"
    else:
        rank = "Перспективный Студент (На пути к мастерству)"

    report = {
        "student_name": student.name,
        "genius_index": genius_index,
        "max_index": 1000,
        "rank": rank,
        "breakdown": {
            "stats_score": round(stats_score, 1),
            "skills_score": round(skills_score, 1),
            "achievements_score": round(ach_score, 1),
            "level_and_potential_score": round(level_score, 1)
        }
    }

    border = "═" * 68
    print(f"\n╔{border}╗")
    print(f"║ {'РАСЧЁТ ИНДЕКСА ГЕНИАЛЬНОСТИ (0 – 1000) (ЗАДАНИЕ 39)':^66} ║")
    print(f"╠{border}╣")
    print(f"║ 1. Характеристики ({stats_sum} оч.):       {report['breakdown']['stats_score']:>6} / 350.0 б.             ║")
    print(f"║ 2. Навыки и База знаний ({avg_skill:.0f}%/{avg_kb:.0f}%): {report['breakdown']['skills_score']:>6} / 350.0 б.             ║")
    print(f"║ 3. Достижения ({unlocked_ach} из {total_ach}):         {report['breakdown']['achievements_score']:>6} / 150.0 б.             ║")
    print(f"║ 4. Уровень ({student.level}) и потенциал ({student.genius_potential}/15): {report['breakdown']['level_and_potential_score']:>6} / 150.0 б.             ║")
    print(f"╠{border}╣")
    print(f"║ ИТОГОВЫЙ ИНДЕКС ГЕНИАЛЬНОСТИ: {f'{genius_index} / 1000':<35} ║")
    print(f"║ ИТОГОВЫЙ ТИТУЛ:               {rank:<35} ║")
    print(f"╚{border}╝")

    if save_report and os.path.exists("data/final_project.json"):
        with open("data/final_project.json", "r", encoding="utf-8") as f:
            proj = json.load(f)
        proj["genius_index"] = genius_index
        proj["genius_rank_final"] = rank
        proj["index_breakdown"] = report["breakdown"]
        with open("data/final_project.json", "w", encoding="utf-8") as f:
            json.dump(proj, f, ensure_ascii=False, indent=4)

    return report




# База данных «Великих умов» с примерными Индексами Гениальности (0–1000) (Задание 40)
GREAT_MINDS_DB = [
    {
        "name": "Альберт Эйнштейн",
        "field": "Теоретическая физика",
        "genius_index": 985,
        "signature_stat": "Интеллект"
    },
    {
        "name": "Леонардо да Винчи",
        "field": "Инженерия, наука и искусство",
        "genius_index": 975,
        "signature_stat": "Креативность"
    },
    {
        "name": "Никола Тесла",
        "field": "Электротехника и изобретательство",
        "genius_index": 960,
        "signature_stat": "Креативность"
    },
    {
        "name": "Алан Тьюринг",
        "field": "Информатика и криптография",
        "genius_index": 950,
        "signature_stat": "Интеллект"
    },
    {
        "name": "Ада Лавлейс",
        "field": "Алгоритмы и программирование",
        "genius_index": 920,
        "signature_stat": "Упорство"
    }
]


def compare_with_great_minds(
    student: Student,
    arsenal: GeniusArsenal = None,
    db_path: str = "data/great_minds.json"
) -> dict:
    """Сравнивает Индекс Гениальности студента с базой данных 'Великих умов' (Задание 40)."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    with open(db_path, "w", encoding="utf-8") as f:
        json.dump(GREAT_MINDS_DB, f, ensure_ascii=False, indent=4)

    report = calculate_genius_index(student, arsenal, save_report=True)
    student_idx = report["genius_index"]

    comparisons = []
    for mind in GREAT_MINDS_DB:
        target_idx = mind["genius_index"]
        proximity_pct = round(min(100.0, (student_idx / target_idx) * 100.0), 1)
        gap = max(0, target_idx - student_idx)
        comparisons.append({
            "name": mind["name"],
            "field": mind["field"],
            "target_index": target_idx,
            "proximity_pct": proximity_pct,
            "gap": gap
        })

    # Ближайший ориентир из базы великих умов
    closest = max(comparisons, key=lambda x: x["proximity_pct"])

    border = "═" * 72
    print(f"\n╔{border}╗")
    print(f"║ {f'СРАВНЕНИЕ С ВЕЛИКИМИ УМАМИ (ИНДЕКС СТУДЕНТА: {student_idx}/1000)':^70} ║")
    print(f"╠{border}╣")
    for c in comparisons:
        bar_len = int(c["proximity_pct"] // 10)
        bar = "█" * bar_len + "░" * (10 - bar_len)
        status_str = "ДОСТИГНУТО!" if c["gap"] == 0 else f"до цели: -{c['gap']} б."
        print(
            f"║ {c['name']:<19} ({c['target_index']} б.) | [{bar}] {c['proximity_pct']:>5.1f}% | {status_str:<16} ║"
        )
    print(f"╠{border}╣")
    print(
        f"║ Ближайший исторический ориентир: {closest['name']} ({closest['proximity_pct']}% близости)".ljust(71) + "║"
    )
    print(f"╚{border}╝")
    print(f"💾 База данных «Великих умов» сохранена в {db_path}")

    return {
        "student_index": student_idx,
        "closest_mind": closest,
        "comparisons": comparisons
    }




def generate_genius_certificate(
    student: Student,
    arsenal: GeniusArsenal = None,
    save_path: str = "assets/genius_certificate.png"
) -> str:
    """Генерирует изображение 'Сертификата Гения' с именем, индексом и датой в grayscale (Задание 41)."""
    from datetime import datetime
    import matplotlib.pyplot as plt
    import matplotlib.patches as patches

    report = calculate_genius_index(student, arsenal, save_report=True)
    genius_index = report["genius_index"]
    rank = report["rank"]
    issue_date = datetime.now().strftime("%d.%m.%Y")

    project_title = "Интеллектуальный движок анализа знаний"
    if os.path.exists("data/final_project.json"):
        with open("data/final_project.json", "r", encoding="utf-8") as f:
            proj = json.load(f)
            project_title = proj.get("title", project_title)

    fig, ax = plt.subplots(figsize=(11, 7.5), facecolor="#FFFFFF")
    ax.set_facecolor("#FAFAFA")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Внешняя и внутренняя декоративные рамки сертификата (grayscale)
    outer_frame = patches.Rectangle(
        (0.03, 0.04), 0.94, 0.92,
        fill=True, facecolor="#F9F9F9", edgecolor="#1A1A1A", linewidth=3.2
    )
    inner_frame = patches.Rectangle(
        (0.048, 0.062), 0.904, 0.876,
        fill=False, edgecolor="#6E6E6E", linewidth=1.2, linestyle="--"
    )
    ax.add_patch(outer_frame)
    ax.add_patch(inner_frame)

    # Угловые акценты
    for cx, cy in [(0.048, 0.062), (0.952, 0.062), (0.048, 0.938), (0.952, 0.938)]:
        ax.scatter([cx], [cy], s=70, color="#1A1A1A", marker="D", zorder=5)

    # Верхний колонтитул
    ax.text(
        0.5, 0.87, "АКАДЕМИЯ АЛГОРИТМОВ И СИСТЕМНОЙ ИНЖЕНЕРИИ",
        ha="center", va="center", fontsize=10.5, fontweight="bold", color="#555555"
    )
    ax.text(
        0.5, 0.79, "СЕРТИФИКАТ ГЕНИЯ",
        ha="center", va="center", fontsize=25, fontweight="bold", color="#111111"
    )
    ax.plot([0.22, 0.78], [0.74, 0.74], color="#222222", linewidth=1.6)

    # Основной текст и имя студента
    ax.text(
        0.5, 0.68, "Настоящим документом подтверждается, что",
        ha="center", va="center", fontsize=12, color="#333333"
    )
    ax.text(
        0.5, 0.60, student.name.upper(),
        ha="center", va="center", fontsize=22, fontweight="bold", color="#000000"
    )
    ax.plot([0.28, 0.72], [0.555, 0.555], color="#888888", linewidth=1.0)

    ax.text(
        0.5, 0.50,
        f"успешно завершил программу «От студента до гения» (Уровень {student.level}, {student.specialization})\n"
        f"и защитил финальный проект «{project_title}»",
        ha="center", va="center", fontsize=10.5, color="#222222", linespacing=1.45
    )

    # Плашка с Индексом Гениальности
    badge = patches.FancyBboxPatch(
        (0.24, 0.31), 0.52, 0.125,
        boxstyle="round,pad=0.015,rounding_size=0.025",
        facecolor="#242424", edgecolor="#000000", linewidth=2.0
    )
    ax.add_patch(badge)
    ax.text(
        0.5, 0.39, f"ИНДЕКС ГЕНИАЛЬНОСТИ: {genius_index} / 1000",
        ha="center", va="center", fontsize=14.5, fontweight="bold", color="#FFFFFF"
    )
    ax.text(
        0.5, 0.34, f"Присвоенный титул: {rank}",
        ha="center", va="center", fontsize=10, color="#E0E0E0"
    )

    # Печать и дата выдачи внизу
    seal_outer = patches.Circle((0.20, 0.17), 0.065, facecolor="#EAEAEA", edgecolor="#222222", linewidth=2.0)
    seal_inner = patches.Circle((0.20, 0.17), 0.053, fill=False, edgecolor="#555555", linewidth=1.0, linestyle=":")
    ax.add_patch(seal_outer)
    ax.add_patch(seal_inner)
    ax.text(0.20, 0.17, "GENIUS\nVERIFIED\n★", ha="center", va="center", fontsize=8, fontweight="bold", color="#111111")

    ax.text(0.50, 0.18, f"Дата выдачи: {issue_date}", ha="center", va="center", fontsize=11, fontweight="bold", color="#111111")
    ax.text(0.50, 0.135, "Рег. № S2G-2026-001", ha="center", va="center", fontsize=9.5, color="#555555")

    ax.plot([0.68, 0.89], [0.165, 0.165], color="#222222", linewidth=1.2)
    ax.text(0.785, 0.19, "Экзаменационная комиссия", ha="center", va="center", fontsize=9.5, fontweight="bold", color="#222222")
    ax.text(0.785, 0.14, "Подпись председателя", ha="center", va="center", fontsize=8.5, color="#555555")

    plt.tight_layout()
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    plt.savefig(save_path, dpi=180, facecolor="#FFFFFF")
    plt.close(fig)
    print(f"📜 Сертификат Гения (grayscale) сгенерирован и сохранён в {save_path}")
    return save_path


if __name__ == "__main__":
    student = Student.load_from_json("data/student_profile.json")
    arsenal = GeniusArsenal.load_from_json("data/knowledge_base.json")
    cert_path = generate_genius_certificate(student, arsenal, save_path="assets/genius_certificate.png")
    student.add_diary_entry(f"Выдан официальный Сертификат Гения ({cert_path})")
    student.save_to_json("data/student_profile.json")
