from functools import lru_cache
from datetime import datetime
import json
import math
import os
import random
from unittest.mock import patch
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches


# Список достижений с условиями проверки (Задание 7)
ACHIEVEMENTS_LIST = [
    {
        "title": "Умник",
        "description": "Интеллект больше 10",
        "condition": lambda s: s.stats["Интеллект"] > 10
    },
    {
        "title": "Творец",
        "description": "Креативность больше 10",
        "condition": lambda s: s.stats["Креативность"] > 10
    },
    {
        "title": "Несгибаемый",
        "description": "Упорство больше 10",
        "condition": lambda s: s.stats["Упорство"] > 10
    },
    {
        "title": "Вундеркинд",
        "description": "Интеллект достиг 15 и выше",
        "condition": lambda s: s.stats["Интеллект"] >= 15
    },
    {
        "title": "Гармоничное развитие",
        "description": "Все характеристики не ниже 13",
        "condition": lambda s: all(val >= 13 for val in s.stats.values())
    },
    {
        "title": "Особый дар",
        "description": "Получен стартовый талант",
        "condition": lambda s: s.talent != "Не определён"
    },
    {
        "title": "Ветеран семестра",
        "description": "Достигнут 5 уровень и выше",
        "condition": lambda s: s.level >= 5
    },
    {
        "title": "Мастер навыка",
        "description": "Хотя бы один навык прокачан до 100%",
        "condition": lambda s: any(v >= 100 for v in s.skills.values())
    },
    {
        "title": "Ученик мастера",
        "description": "Найден личный ментор (ускорение навыков ×2)",
        "condition": lambda s: s.mentor != "Нет ментора"
    }
]

# Пул случайных событий дня (Задание 10)
DAILY_EVENTS = [
    {
        "text": "Вы нашли редкую книгу по алгоритмам в библиотеке",
        "changes": {"Интеллект": +2}
    },
    {
        "text": "Вы проспали утреннюю лекцию",
        "changes": {"Упорство": -1, "Интеллект": -1}
    },
    {
        "text": "Посетили вечерний хакатон и придумали крутую идею",
        "changes": {"Креативность": +2, "Упорство": +1}
    },
    {
        "text": "Весь день провели в соцсетях вместо подготовки",
        "changes": {"Упорство": -2}
    },
    {
        "text": "Помогли одногруппнику разобраться со сложной темой",
        "changes": {"Интеллект": +1, "Креативность": +1}
    },
    {
        "text": "Сдали сложную лабораторную работу с первого раза",
        "changes": {"Упорство": +2}
    },
    {
        "text": "Словили творческий кризис перед дедлайном",
        "changes": {"Креативность": -1}
    }
]

# Специализации и коэффициенты получения опыта (Задание 11)
SPECIALIZATIONS = {
    "Программист": {
        "description": "Фокус на разработке кода и алгоритмах",
        "multipliers": {
            "Интеллект": 1.3,
            "Креативность": 1.0,
            "Упорство": 1.2
        }
    },
    "Дизайнер": {
        "description": "Фокус на визуале, UX и нестандартных идеях",
        "multipliers": {
            "Интеллект": 1.0,
            "Креативность": 1.4,
            "Упорство": 1.1
        }
    },
    "Аналитик": {
        "description": "Фокус на данных, логике и исследованиях",
        "multipliers": {
            "Интеллект": 1.4,
            "Креативность": 0.9,
            "Упорство": 1.2
        }
    }
}

# 5 вопросов теста на профпригодность и потенциал гения (Задание 13)
APTITUDE_QUESTIONS = [
    {
        "question": "1. Как вы действуете, столкнувшись со сложной незнакомой задачей?",
        "options": [
            ("Ищу готовое решение по шаблону", 1),
            ("Разбиваю задачу на подзадачи и ищу закономерности", 3),
            ("Пробую разные варианты наугад, пока не сработает", 2)
        ]
    },
    {
        "question": "2. Что для вас важнее при работе над учебным проектом?",
        "options": [
            ("Просто сдать работу вовремя без лишних усилий", 1),
            ("Сделать чистую архитектуру и оптимизировать алгоритмы", 3),
            ("Придумать оригинальную подачу и нестандартный интерфейс", 2)
        ]
    },
    {
        "question": "3. Как вы относитесь к ошибкам и багам в коде?",
        "options": [
            ("Расстраиваюсь и откладываю задачу на потом", 1),
            ("Анализирую логи и нахожу первопричину", 3),
            ("Спрашиваю подсказку у коллег или нейросети", 2)
        ]
    },
    {
        "question": "4. Как вы предпочитаете изучать новые технологии?",
        "options": [
            ("Смотрю короткие обзоры без практики", 1),
            ("Читаю документацию и сразу пишу пет-проект", 3),
            ("Прохожу интерактивные тренажёры по шагам", 2)
        ]
    },
    {
        "question": "5. Сколько времени вы готовы уделять сложной головоломке?",
        "options": [
            ("Не больше 10 минут, потом теряю интерес", 1),
            ("Буду разбираться до победного, пока не найду лучшее решение", 3),
            ("Попробую пару подходов и сделаю перерыв", 2)
        ]
    }
]

# Каталог навыков для изучения (Skill Tree, Задание 21)
SKILLS_CATALOG = [
    {"name": "Алгоритмы и структуры данных", "category": "Интеллект", "difficulty": 2, "xp_reward": 80},
    {"name": "Python и ООП", "category": "Интеллект", "difficulty": 1, "xp_reward": 60},
    {"name": "UI/UX Прототипирование", "category": "Креативность", "difficulty": 1, "xp_reward": 60},
    {"name": "Машинное обучение", "category": "Интеллект", "difficulty": 3, "xp_reward": 110},
    {"name": "Тайм-менеджмент и фокус", "category": "Упорство", "difficulty": 1, "xp_reward": 50}
]

# Пул менторов для случайной встречи (Задание 22)
MENTORS_POOL = [
    "Архитектор ПО (Senior Python Developer)",
    "Тимлид алгоритмической команды",
    "Ведущий исследователь Data Science",
    "Профессор кафедры компьютерных наук"
]


SKILLS_MAP: dict[str, dict] = {item["name"]: item for item in SKILLS_CATALOG}

def safe_int_input(prompt: str, min_val: int = None, max_val: int = None) -> int:
    """Безопасный ввод целого числа с проверкой через try/except и циклом валидации (Задание 16)."""
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print(f"❌ Ошибка ввода: '{raw}' не является целым числом. Попробуйте снова.")
            continue

        if min_val is not None and value < min_val:
            print(f"⚠️ Значение не может быть меньше {min_val}. Попробуйте снова.")
            continue
        if max_val is not None and value > max_val:
            print(f"⚠️ Значение не может быть больше {max_val}. Попробуйте снова.")
            continue

        return value


class Student:
    def __init__(
        self,
        name: str,
        age: int,
        intelligence: int = 10,
        creativity: int = 10,
        perseverance: int = 10,
        log_path: str = "data/game_log.txt",
        enable_logging: bool = True
    ) -> None:
        """Выполняет операцию `__init__`."""
        self.name = name
        self.age = age
        self.level = 1
        self.xp = 0
        self.talent = "Не определён"
        self.specialization = "Не выбрана"
        self.xp_multipliers = {"Интеллект": 1.0, "Креативность": 1.0, "Упорство": 1.0}
        self.genius_potential = 0
        self.genius_rank = "Не определён"
        self.mentor = "Нет ментора"
        self.skill_speed_multiplier = 1.0
        self.stats = {
            "Интеллект": intelligence,
            "Креативность": creativity,
            "Упорство": perseverance
        }
        self.skills = {item["name"]: 0 for item in SKILLS_CATALOG}
        self.statuses = []
        self.achievements = []
        self.diary = []
        self.semester_history = []
        self.log_path = log_path
        self.enable_logging = enable_logging
        self.update_statuses(silent=True)

    def log_event(self, message: str) -> None:
        """Автоматически записывает событие или изменение характеристик в game_log.txt (Задание 17)."""
        if not getattr(self, "enable_logging", True):
            return
        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = f"[{timestamp}] [{self.name}] {message}\n"
        with open(self.log_path, "a", encoding="utf-8") as f:
            f.write(line)

    def _change_stat(self, stat_name: str, delta: int, reason: str = "") -> None:
        """Изменяет характеристику, не опуская её ниже 0, и сразу логирует изменение."""
        if delta == 0:
            return
        old_val = self.stats[stat_name]
        new_val = max(0, old_val + delta)
        self.stats[stat_name] = new_val
        sign = "+" if delta > 0 else ""
        reason_str = f" | Причина: {reason}" if reason else ""
        self.log_event(f"ИЗМЕНЕНИЕ СТАТА: {stat_name} {old_val} -> {new_val} ({sign}{delta}){reason_str}")

    def xp_to_next_level(self) -> int:
        """Выполняет операцию `xp_to_next_level`."""
        return calculate_xp(self.level)

    def update_statuses(self, silent: bool = False) -> list:
        """Обновляет статусы штрафов и бонусов в зависимости от характеристик (Задание 14)."""
        new_statuses = []

        if self.stats["Упорство"] < 5:
            new_statuses.append("Выгорание")
        if self.stats["Интеллект"] > 20:
            new_statuses.append("Одаренный")

        for st in new_statuses:
            if st not in self.statuses:
                self.log_event(f"СТАТУС ПОЛУЧЕН: «{st}» (Упорство={self.stats['Упорство']}, Интеллект={self.stats['Интеллект']})")
                if not silent:
                    if st == "Выгорание":
                        print("⚠️ ВНИМАНИЕ! Упорство упало ниже 5 — получен статус «Выгорание» (весь опыт делится на 2)!")
                    elif st == "Одаренный":
                        print("🌟 БОНУС! Интеллект превысил 20 — получен статус «Одаренный» (+25% к опыту)!")

        for old_st in self.statuses:
            if old_st not in new_statuses:
                self.log_event(f"СТАТУС СНЯТ: «{old_st}»")
                if not silent:
                    print(f"✅ Статус «{old_st}» снят.")

        self.statuses = new_statuses
        return self.statuses

    def find_mentor(self, max_attempts: int = 6, chance: float = 0.45) -> bool:
        """Цикл с условием для случайной встречи с ментором, ускоряющим навыки в 2 раза (Задание 22)."""
        print("\n🧭 === ПОИСК МЕНТОРА НА ПРОФИЛЬНОМ МИТАПЕ ===")
        attempts = 0
        mentor_found = False

        while attempts < max_attempts and not mentor_found:
            attempts += 1
            roll = random.random()
            if roll <= chance:
                mentor_found = True
                self.mentor = random.choice(MENTORS_POOL)
                self.skill_speed_multiplier = 2.0
                print(f"🤝 Попытка #{attempts}: Удача! Вы познакомились с ментором — {self.mentor}!")
                print("⚡ Бонус ментора активен: скорость изучения всех навыков увеличена в 2 раза (×2.0)!")
                self.log_event(f"МЕНТОР: Встречен ментор «{self.mentor}» на попытке #{attempts} (ускорение навыков ×2)")
                self.add_diary_entry(f"Встречен ментор: {self.mentor} (изучение навыков ×2)")
                self.check_achievements()
            else:
                print(f"🔍 Попытка #{attempts}/{max_attempts}: Пока подходящего наставника не встретилось, продолжаем поиск...")

        if not mentor_found:
            print("ℹ️ В этот раз ментора встретить не удалось. Попробуйте заглянуть на следующий митап!")
            self.log_event(f"МЕНТОР: Поиск завершён без результата после {attempts} попыток")

        return mentor_found

    def train_skill(self, skill_name: str, hours_per_session: int = 2) -> int:
        """В цикле прокачивает выбранный навык от текущего уровня до 100% с учётом ментора (Задания 21, 22)."""
        skill_meta = SKILLS_MAP.get(skill_name)
        if skill_meta is None:
            available = ", ".join([s["name"] for s in SKILLS_CATALOG])
            print(f"❌ Навык «{skill_name}» не найден. Доступные: {available}")
            return 0

        if skill_name not in self.skills:
            self.skills[skill_name] = 0

        current = self.skills[skill_name]
        if current >= 100:
            print(f"✅ Навык «{skill_name}» уже полностью изучен (100/100)!")
            return 0

        mentor_note = f" | Ментор: {self.mentor} (скорость ×{self.skill_speed_multiplier:.0f})" if self.skill_speed_multiplier > 1.0 else ""
        print(f"\n📖 === ИЗУЧЕНИЕ НАВЫКА: «{skill_name}» (Старт: {current}/100{mentor_note}) ===")
        difficulty = skill_meta["difficulty"]
        category = skill_meta["category"]
        stat_bonus = max(1, self.stats.get(category, 10) // 6)

        sessions = 0
        total_hours = 0

        while self.skills[skill_name] < 100:
            sessions += 1
            total_hours += hours_per_session
            base_gain = max(6, round((14 + stat_bonus) / difficulty))
            raw_gain = (base_gain + random.randint(0, 4)) * self.skill_speed_multiplier
            gain = min(100 - self.skills[skill_name], round(raw_gain))
            self.skills[skill_name] += gain

            bar_len = self.skills[skill_name] // 5
            bar = "█" * bar_len + "░" * (20 - bar_len)
            print(f"   Сессия #{sessions:>2} (+{hours_per_session} ч.): [{bar}] {self.skills[skill_name]:>3}/100 (+{gain}%)")

        print(f"🎓 Навык «{skill_name}» полностью освоен (100/100) за {sessions} сессий ({total_hours} уч. часов)!")
        self.log_event(f"НАВЫК ОСВОЕН: «{skill_name}» (100/100 за {total_hours} часов, множитель ×{self.skill_speed_multiplier})")
        self.gain_xp(skill_meta["xp_reward"], category=category)
        self.add_diary_entry(f"Изучен навык «{skill_name}» на 100% ({total_hours} ч.)")
        self.check_achievements()
        return total_hours

    def optimize_study_hours(self, total_hours: int = 20, hours_per_session: int = 2, apply_plan: bool = True) -> dict:
        """Распределяет бюджет часов между навыками (DP-рюкзак) для максимизации XP и уровня (Задание 23)."""
        print(f"\n🧮 === ОПТИМИЗАЦИЯ УЧЕБНОГО ВРЕМЕНИ (БЮДЖЕТ: {total_hours} ЧАСОВ) ===")
        self.update_statuses(silent=True)

        candidates = []
        for meta in SKILLS_CATALOG:
            name = meta["name"]
            current = self.skills.get(name, 0)
            if current >= 100:
                continue

            remaining_pct = 100 - current
            difficulty = meta["difficulty"]
            category = meta["category"]
            stat_bonus = max(1, self.stats.get(category, 10) // 6)
            avg_gain_per_session = (max(6, round((14 + stat_bonus) / difficulty)) + 2) * self.skill_speed_multiplier
            est_sessions = max(1, math.ceil(remaining_pct / avg_gain_per_session))
            est_hours = est_sessions * hours_per_session

            # Эффективная награда XP с учётом специализации и статусов
            mult = self.xp_multipliers.get(category, 1.0)
            eff_xp = meta["xp_reward"] * mult
            if "Одаренный" in self.statuses:
                eff_xp *= 1.25
            if "Выгорание" in self.statuses:
                eff_xp /= 2
            eff_xp = round(eff_xp)

            candidates.append({
                "name": name,
                "category": category,
                "est_hours": est_hours,
                "eff_xp": eff_xp,
                "efficiency": round(eff_xp / est_hours, 2)
            })

        if not candidates:
            print("🎉 Все навыки в каталоге уже освоены на 100%!")
            return {"selected_skills": [], "used_hours": 0, "expected_xp": 0}

        # Динамическое программирование (0-1 Knapsack) по бюджету часов
        n = len(candidates)
        dp = [[0] * (total_hours + 1) for _ in range(n + 1)]

        for i in range(1, n + 1):
            w = candidates[i - 1]["est_hours"]
            v = candidates[i - 1]["eff_xp"]
            for h in range(total_hours + 1):
                dp[i][h] = dp[i - 1][h]
                if w <= h and dp[i - 1][h - w] + v > dp[i][h]:
                    dp[i][h] = dp[i - 1][h - w] + v

        # Восстанавливаем оптимальный набор навыков
        selected = []
        rem_h = total_hours
        for i in range(n, 0, -1):
            if dp[i][rem_h] != dp[i - 1][rem_h]:
                item = candidates[i - 1]
                selected.append(item)
                rem_h -= item["est_hours"]
        selected.reverse()

        used_hours = sum(x["est_hours"] for x in selected)
        expected_xp = sum(x["eff_xp"] for x in selected)

        print("📋 Оптимальный учебный план:")
        for idx, item in enumerate(selected, 1):
            print(
                f"   {idx}. {item['name']} — ~{item['est_hours']} ч. | "
                f"Награда: +{item['eff_xp']} XP ({item['efficiency']} XP/час)"
            )
        print(f"⏱️ Итого запланировано: {used_hours} из {total_hours} ч. | Ожидаемый прирост: +{expected_xp} XP")
        self.log_event(
            f"ОПТИМИЗАЦИЯ: План на {used_hours}/{total_hours} ч. ({len(selected)} навыков, прогноз +{expected_xp} XP)"
        )

        if apply_plan and selected:
            start_lvl = self.level
            for item in selected:
                self.train_skill(item["name"], hours_per_session=hours_per_session)
            print(f"🚀 Учебный план выполнен! Уровень персонажа: {start_lvl} -> {self.level}")

        return {
            "selected_skills": [x["name"] for x in selected],
            "used_hours": used_hours,
            "expected_xp": expected_xp
        }

    def show_skills(self) -> None:
        """Выводит список всех навыков из Skill Tree и текущий прогресс их изучения."""
        border = "═" * 54
        print(f"╔{border}╗")
        print(f"║ {'ДЕРЕВО НАВЫКОВ (SKILL TREE)':^52} ║")
        print(f"╠{border}╣")
        for skill_name, progress in self.skills.items():
            bar_len = progress // 10
            bar = "█" * bar_len + "░" * (10 - bar_len)
            print(f"║ {skill_name:<33} [{bar}] {progress:>3}% ║")
        print(f"╚{border}╝")

    def simulate_semester(self, days: int = 100) -> list:
        """Симулирует N дней обучения: ежедневно начисляет опыт и случайно меняет статы (Задание 19)."""
        print(f"\n📚 === СИМУЛЯЦИЯ УЧЕБНОГО СЕМЕСТРА ({days} ДНЕЙ) ===")
        start_level = self.level
        start_stats = self.stats.copy()
        self.semester_history = []
        total_earned_xp = 0
        stat_keys = list(self.stats.keys())

        self.log_event(f"СТАРТ СЕМЕСТРА: симуляция на {days} дней (Уровень {start_level}, Статы: {start_stats})")

        for day in range(1, days + 1):
            category = random.choice(stat_keys)
            base_xp = random.randint(15, 35)
            earned = self.gain_xp(base_xp, category=category, silent=True)
            total_earned_xp += earned

            changed_stat = random.choice(stat_keys)
            delta = random.choices([-1, 0, 1, 2], weights=[0.20, 0.35, 0.35, 0.10])[0]
            if delta != 0:
                self._change_stat(changed_stat, delta, reason=f"День семестра #{day}")

            self.update_statuses(silent=True)
            self.check_achievements(silent=True)

            self.semester_history.append({
                "day": day,
                "level": self.level,
                "xp": self.xp,
                "cumulative_xp": total_earned_xp,
                "earned_today": earned,
                "stats": self.stats.copy()
            })

            if day % 25 == 0:
                print(
                    f"📅 День {day:>3}/{days}: Уровень {self.level} | XP {self.xp}/{self.xp_to_next_level()} | "
                    f"Инт: {self.stats['Интеллект']}, Креат: {self.stats['Креативность']}, Упор: {self.stats['Упорство']}"
                )

        summary = (
            f"Завершён семестр ({days} дн.): Ур. {start_level} -> {self.level}, "
            f"набрано {total_earned_xp} XP"
        )
        print(f"\n✅ {summary}")
        print("📊 Изменение характеристик за семестр:")
        for k in stat_keys:
            diff = self.stats[k] - start_stats[k]
            sign = "+" if diff >= 0 else ""
            print(f"   • {k}: {start_stats[k]} -> {self.stats[k]} ({sign}{diff})")

        self.log_event(f"ИТОГ СЕМЕСТРА: {summary} | Финальные статы: {self.stats}")
        self.add_diary_entry(summary)
        return self.semester_history

    def plot_semester_progress(self, save_path: str = "assets/semester_progress.png") -> None:
        """Строит линейный график роста уровня и накопленного опыта за семестр в grayscale (Задание 20)."""
        if not self.semester_history:
            self.simulate_semester(days=100)

        days = [item["day"] for item in self.semester_history]
        levels = [item["level"] for item in self.semester_history]

        cum_xp = []
        running = 0
        for item in self.semester_history:
            if "cumulative_xp" in item:
                cum_xp.append(item["cumulative_xp"])
            else:
                running += item.get("earned_today", 0)
                cum_xp.append(running)

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7), sharex=True, facecolor="#FFFFFF")

        ax1.set_facecolor("#F8F8F8")
        ax1.plot(days, cum_xp, color="#1A1A1A", linewidth=2.3, label="Накопленный опыт (XP)")
        ax1.fill_between(days, cum_xp, color="#8C8C8C", alpha=0.25)
        ax1.set_ylabel("Накопленный XP", fontsize=11, fontweight="bold", color="#111111")
        ax1.set_title(
            f"Динамика роста персонажа за семестр ({len(days)} дней) — {self.name}",
            fontsize=13, fontweight="bold", color="#111111", pad=12
        )
        ax1.grid(True, linestyle="--", linewidth=0.7, color="#BDBDBD")
        ax1.legend(loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor="#999999")
        ax1.tick_params(colors="#222222")

        ax2.set_facecolor("#F8F8F8")
        ax2.step(days, levels, where="post", color="#333333", linewidth=2.3, label="Уровень студента")
        ax2.scatter([days[0], days[-1]], [levels[0], levels[-1]], color="#111111", zorder=5, s=45)
        ax2.annotate(
            f"Старт: Ур. {levels[0]}",
            xy=(days[0], levels[0]),
            xytext=(days[0] + 4, levels[0] + 0.15),
            fontsize=9.5, fontweight="bold", color="#111111"
        )
        ax2.annotate(
            f"Финиш: Ур. {levels[-1]}",
            xy=(days[-1], levels[-1]),
            xytext=(max(1, days[-1] - 18), levels[-1] - 0.35),
            fontsize=9.5, fontweight="bold", color="#111111"
        )
        ax2.set_xlabel("День учебного семестра", fontsize=11, fontweight="bold", color="#111111")
        ax2.set_ylabel("Уровень", fontsize=11, fontweight="bold", color="#111111")
        ax2.set_yticks(range(min(levels), max(levels) + 2))
        ax2.grid(True, linestyle="--", linewidth=0.7, color="#BDBDBD")
        ax2.legend(loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor="#999999")
        ax2.tick_params(colors="#222222")

        for ax in (ax1, ax2):
            for spine in ax.spines.values():
                spine.set_color("#424242")

        plt.tight_layout()
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=150, facecolor="#FFFFFF")
        plt.close(fig)
        print(f"📈 Линейный график прогресса (grayscale) сохранён в {save_path}")

    def take_aptitude_test(self, test_answers: list = None) -> int:
        """Проводит тест на профпригодность из 5 вопросов с валидацией ввода (Задания 13, 16)."""
        print("\n🧠 === ТЕСТ НА ПРОФПРИГОДНОСТЬ И ПОТЕНЦИАЛ ГЕНИЯ ===")
        total_score = 0

        for idx, item in enumerate(APTITUDE_QUESTIONS):
            print(f"\n{item['question']}")
            for opt_num, (opt_text, _) in enumerate(item["options"], 1):
                print(f"   {opt_num}) {opt_text}")

            if test_answers is not None and idx < len(test_answers):
                choice = test_answers[idx]
                print(f"Выбран ответ: {choice}")
            else:
                choice = safe_int_input("Ваш выбор (1-3): ", min_val=1, max_val=len(item["options"]))

            points = item["options"][choice - 1][1]
            total_score += points

        self.genius_potential = total_score

        if total_score >= 13:
            self.genius_rank = "Скрытый гений (высочайший потенциал)"
        elif total_score >= 9:
            self.genius_rank = "Перспективный талант (уверенный рост)"
        else:
            self.genius_rank = "Начинающий исследователь (базовый уровень)"

        print(f"\n📊 Результат теста: {self.genius_potential} / 15 баллов.")
        print(f"🌟 Определён потенциал: {self.genius_rank}")
        self.log_event(f"СОБЫТИЕ: Пройден тест на профпригодность ({self.genius_potential}/15 — {self.genius_rank})")
        self.add_diary_entry(f"Пройден тест на профпригодность: {self.genius_potential}/15 ({self.genius_rank})")
        return total_score

    def choose_specialization(self, spec_name: str) -> bool:
        """Устанавливает специализацию студента и обновляет коэффициенты XP (Задание 11)."""
        if spec_name not in SPECIALIZATIONS:
            print(f"❌ Неизвестная специализация: {spec_name}. Доступны: {', '.join(SPECIALIZATIONS.keys())}")
            return False

        self.specialization = spec_name
        self.xp_multipliers = SPECIALIZATIONS[spec_name]["multipliers"].copy()
        mult_str = ", ".join([f"{k}: x{v}" for k, v in self.xp_multipliers.items()])
        print(f"🎓 Выбрана специализация: {self.specialization} ({SPECIALIZATIONS[spec_name]['description']})")
        print(f"📈 Коэффициенты опыта: {mult_str}")
        self.log_event(f"СОБЫТИЕ: Выбрана специализация «{self.specialization}» ({mult_str})")
        self.add_diary_entry(f"Выбрана специализация «{self.specialization}» ({mult_str})")
        return True

    def gain_xp(self, base_xp: int, category: str = "Интеллект", silent: bool = False) -> int:
        """Начисляет опыт с учётом специализации, штрафа «Выгорание» и бонуса «Одаренный»."""
        self.update_statuses(silent=True)
        mult = self.xp_multipliers.get(category, 1.0)
        earned_xp = base_xp * mult
        notes = [f"база {base_xp} × {mult}"]

        if "Одаренный" in self.statuses:
            earned_xp *= 1.25
            notes.append("бонус «Одаренный» ×1.25")

        if "Выгорание" in self.statuses:
            earned_xp /= 2
            notes.append("штраф «Выгорание» ÷2")

        earned_xp = round(earned_xp)
        self.xp += earned_xp
        if not silent:
            print(f"✨ Получено {earned_xp} XP ({', '.join(notes)}). Всего XP: {self.xp}/{self.xp_to_next_level()}")
        self.log_event(f"ОПЫТ: +{earned_xp} XP ({', '.join(notes)}), текущий прогресс {self.xp}/{self.xp_to_next_level()} XP")

        while self.xp >= self.xp_to_next_level():
            self.xp -= self.xp_to_next_level()
            self.level += 1
            if not silent:
                print(f"🎉 LEVEL UP! {self.name} достиг {self.level} уровня!")
            self.log_event(f"УРОВЕНЬ ПОВЫШЕН: достигнут уровень {self.level}")
            if not silent:
                self.add_diary_entry(f"Достигнут {self.level} уровень!")

        return earned_xp

    def play_guess_number(self, max_num: int = 20, max_attempts: int = 4, test_guesses: list = None) -> bool:
        """Мини-игра 'Угадай число' с циклом while и защитой ввода (Задания 12, 16)."""
        secret = random.randint(1, max_num)
        attempts = 0
        print(f"\n🎮 Мини-игра «Угадай число» от 1 до {max_num}! У вас {max_attempts} попыток.")

        while attempts < max_attempts:
            if test_guesses is not None and attempts < len(test_guesses):
                guess = test_guesses[attempts]
                print(f"Попытка {attempts + 1}/{max_attempts}: {guess}")
            else:
                guess = safe_int_input(
                    f"Попытка {attempts + 1}/{max_attempts}. Введите число (1-{max_num}): ",
                    min_val=1,
                    max_val=max_num
                )

            attempts += 1

            if guess == secret:
                print(f"🎯 Поздравляем! Вы угадали число {secret} за {attempts} попыток!")
                self.log_event(f"СОБЫТИЕ: Победа в мини-игре «Угадай число» (попыток: {attempts})")
                self.gain_xp(40, category="Интеллект")
                self.add_diary_entry("Победа в мини-игре «Угадай число» (+опыт)")
                return True
            elif guess < secret:
                print("🔼 Загаданное число больше.")
            else:
                print("🔽 Загаданное число меньше.")

        self._change_stat("Упорство", -1, reason="Поражение в мини-игре «Угадай число»")
        print(f"💥 Попытки закончились! Было загадано число {secret}. Упорство -1 (теперь {self.stats['Упорство']}).")
        self.update_statuses()
        self.add_diary_entry("Поражение в мини-игре «Угадай число» (Упорство -1)")
        return False

    def add_diary_entry(self, event: str, date_str: str = None) -> None:
        """Добавляет строковую запись с датой и событием в дневник студента (Задание 8)."""
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        entry = f"[{date_str}] {event}"
        self.diary.append(entry)
        print(f"📝 Запись в дневник: {entry}")

    def show_recent_diary(self, count: int = 5) -> None:
        """Выводит последние N записей из дневника студента."""
        border = "═" * 54
        print(f"╔{border}╗")
        print(f"║ {f'ДНЕВНИК СТУДЕНТА (ПОСЛЕДНИЕ {count} ЗАПИСЕЙ)':^52} ║")
        print(f"╠{border}╣")
        if not self.diary:
            print(f"║ {'Записей пока нет.':<52} ║")
        else:
            for entry in self.diary[-count:]:
                print(f"║ {entry:<52} ║")
        print(f"╚{border}╝")

    def allocate_points(self, intelligence: int, creativity: int, perseverance: int, limit: int = 10) -> bool:
        """Распределяет стартовые очки по характеристикам с проверкой лимита (ветвления)."""
        total = intelligence + creativity + perseverance

        if intelligence < 0 or creativity < 0 or perseverance < 0:
            print("❌ Ошибка: нельзя начислять отрицательное количество очков!")
            return False
        elif total > limit:
            print(f"❌ Ошибка: превышен лимит очков! Вы пытаетесь распределить {total} из {limit}.")
            return False
        else:
            self._change_stat("Интеллект", intelligence, reason="Распределение стартовых очков")
            self._change_stat("Креативность", creativity, reason="Распределение стартовых очков")
            self._change_stat("Упорство", perseverance, reason="Распределение стартовых очков")
            self.update_statuses()
            if total < limit:
                remaining = limit - total
                print(f"⚠️ Очки распределены (+{intelligence}, +{creativity}, +{perseverance}), осталось: {remaining}.")
            else:
                print(f"✅ Все {limit} стартовых очков успешно распределены: Интеллект +{intelligence}, Креативность +{creativity}, Упорство +{perseverance}.")
            return True

    def apply_random_talent(self) -> None:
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
        self.log_event(f"СОБЫТИЕ: Получен стартовый талант «{self.talent}»")

        for stat, bonus in bonuses.items():
            self._change_stat(stat, bonus, reason=f"Талант «{talent_name}»")

        print(f"🎲 Выпал стартовый талант: {self.talent}!")
        self.update_statuses()

    def trigger_daily_event(self) -> dict:
        """Генерирует случайное событие дня и изменяет характеристики студента (Задание 10)."""
        event = random.choice(DAILY_EVENTS)
        changes_desc = []

        self.log_event(f"СОБЫТИЕ ДНЯ: {event['text']}")
        for stat, delta in event["changes"].items():
            self._change_stat(stat, delta, reason=f"Событие дня: {event['text']}")
            sign = "+" if delta > 0 else ""
            changes_desc.append(f"{stat} {sign}{delta}")

        summary = f"Событие дня: {event['text']} ({', '.join(changes_desc)})"
        print(f"⚡ {summary}")
        self.update_statuses()
        self.add_diary_entry(summary)
        self.check_achievements()
        return event

    def check_achievements(self, silent: bool = False) -> list:
        """Проверяет условия достижений и добавляет новые в профиль студента."""
        newly_unlocked = []
        for ach in ACHIEVEMENTS_LIST:
            title = ach["title"]
            if title not in self.achievements and ach["condition"](self):
                self.achievements.append(title)
                newly_unlocked.append(title)
                if not silent:
                    print(f"🏆 Получено достижение: «{title}» — {ach['description']}!")
                self.log_event(f"ДОСТИЖЕНИЕ: Открыта ачивка «{title}» ({ach['description']})")

        if not newly_unlocked and not silent:
            print("ℹ️ Новых достижений пока не открыто.")
        return newly_unlocked

    def plot_stats_radar(self, save_path: str = "assets/starting_stats.png") -> None:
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

    def save_to_json(self, filepath: str = "data/student_profile.json") -> None:
        """Сохраняет профиль студента в JSON-файл."""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        self.update_statuses(silent=True)
        data = {
            "name": self.name,
            "age": self.age,
            "level": self.level,
            "xp": self.xp,
            "talent": self.talent,
            "specialization": self.specialization,
            "xp_multipliers": self.xp_multipliers,
            "genius_potential": self.genius_potential,
            "genius_rank": self.genius_rank,
            "mentor": self.mentor,
            "skill_speed_multiplier": self.skill_speed_multiplier,
            "statuses": self.statuses,
            "stats": self.stats,
            "skills": self.skills,
            "achievements": self.achievements,
            "diary": self.diary,
            "semester_history": self.semester_history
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
        student.specialization = data.get("specialization", "Не выбрана")
        student.xp_multipliers = data.get("xp_multipliers", {"Интеллект": 1.0, "Креативность": 1.0, "Упорство": 1.0})
        student.genius_potential = data.get("genius_potential", 0)
        student.genius_rank = data.get("genius_rank", "Не определён")
        student.mentor = data.get("mentor", "Нет ментора")
        student.skill_speed_multiplier = data.get("skill_speed_multiplier", 1.0)
        saved_skills = data.get("skills", {})
        student.skills.update(saved_skills)
        student.achievements = data.get("achievements", [])
        student.diary = data.get("diary", [])
        student.semester_history = data.get("semester_history", [])
        student.update_statuses(silent=True)
        print(f"📂 Профиль успешно загружен из файла: {filepath}")
        return student

    def show_profile(self) -> None:
        """Выполняет операцию `show_profile`."""
        self.update_statuses(silent=True)
        border = "═" * 54
        ach_text = ", ".join(self.achievements) if self.achievements else "Пока нет"
        status_text = ", ".join(self.statuses) if self.statuses else "Норма (без штрафов)"
        mult_text = ", ".join([f"{k[:3]}. x{v}" for k, v in self.xp_multipliers.items()])
        pot_text = f"{self.genius_potential}/15 — {self.genius_rank}" if self.genius_potential else "Не пройден"
        print(f"╔{border}╗")
        print(f"║ {'ПРОФИЛЬ СТУДЕНТА':^52} ║")
        print(f"╠{border}╣")
        print(f"║ Имя:          {self.name:<38} ║")
        print(f"║ Возраст:      {self.age:<38} ║")
        print(f"║ Специализ.:   {self.specialization:<38} ║")
        print(f"║ Ментор:       {self.mentor:<38} ║")
        print(f"║ Множители XP: {mult_text:<38} ║")
        print(f"║ Статусы:      {status_text:<38} ║")
        print(f"║ Потенциал:    {pot_text:<38} ║")
        print(f"║ Уровень:      {self.level:<38} ║")
        print(f"║ Опыт (XP):    {f'{self.xp} / {self.xp_to_next_level()}':<38} ║")
        print(f"║ Талант:       {self.talent:<38} ║")
        print(f"╠{border}╣")
        print(f"║ {'ХАРАКТЕРИСТИКИ':^52} ║")
        print(f"╠{border}╣")
        for stat_name, value in self.stats.items():
            print(f"║ {stat_name:<14} {value:>37} ║")
        print(f"╠{border}╣")
        print(f"║ {'ДОСТИЖЕНИЯ':^52} ║")
        print(f"╠{border}╣")
        print(f"║ {ach_text:<52} ║")
        print(f"╚{border}╝")


def interactive_allocation(student: Student, limit: int = 10) -> None:
    """Интерактивное распределение стартовых очков с циклом валидации (Задания 3, 16)."""
    while True:
        print(f"\nУ вас есть {limit} стартовых очков.")
        intel = safe_int_input("Сколько очков добавить в Интеллект? ", min_val=0, max_val=limit)
        creat = safe_int_input("Сколько очков добавить в Креативность? ", min_val=0, max_val=limit)
        persev = safe_int_input("Сколько очков добавить в Упорство? ", min_val=0, max_val=limit)

        if student.allocate_points(intel, creat, persev, limit=limit):
            break
        print("🔄 Повторите распределение очков так, чтобы сумма не превышала лимит.")


def specialization_menu(student: Student) -> None:
    """Интерактивное меню выбора специализации с циклом валидации (Задания 11, 16)."""
    options = list(SPECIALIZATIONS.keys())
    print("\n=== ВЫБОР СПЕЦИАЛИЗАЦИИ ===")
    for idx, name in enumerate(options, 1):
        mults = SPECIALIZATIONS[name]["multipliers"]
        print(f"{idx}. {name} — {SPECIALIZATIONS[name]['description']} (Множители: {mults})")

    choice = safe_int_input("Введите номер специализации (1-3): ", min_val=1, max_val=len(options))
    student.choose_specialization(options[choice - 1])


def plot_decision_tree(save_path: str = "assets/decision_tree.png") -> None:
    """Строит граф дерева решений выбора специализации строго в оттенках серого (Задание 15)."""
    fig, ax = plt.subplots(figsize=(11, 7), facecolor="#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    def draw_node(x: object, y: object, w: object, h: object, text: object, bg_color: object = "#F0F0F0", text_color: object = "#111111", border_color: object = "#222222", lw: object = 1.6, fontsize: object = 9.5) -> None:
        """Выполняет операцию `draw_node`."""
        box = patches.FancyBboxPatch(
            (x - w / 2, y - h / 2), w, h,
            boxstyle="round,pad=0.015,rounding_size=0.02",
            facecolor=bg_color, edgecolor=border_color, linewidth=lw
        )
        ax.add_patch(box)
        ax.text(x, y, text, ha="center", va="center", color=text_color, fontsize=fontsize, fontweight="bold")

    def draw_arrow(x1: object, y1: object, x2: object, y2: object, label: object = "") -> None:
        """Выполняет операцию `draw_arrow`."""
        ax.annotate(
            "", xy=(x2, y2), xytext=(x1, y1),
            arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.6, shrinkA=0, shrinkB=0)
        )
        if label:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            ax.text(mx, my, label, ha="center", va="center", fontsize=8.5, color="#111111",
                    bbox=dict(boxstyle="round,pad=0.15", facecolor="#FFFFFF", edgecolor="#BDBDBD", lw=0.8))

    ax.text(0.5, 0.96, "Дерево решений: Выбор специализации студента", ha="center", va="center",
            fontsize=14, fontweight="bold", color="#111111")

    draw_node(0.5, 0.86, 0.34, 0.075, "СТАРТ: Склонности и интересы\nстудента", bg_color="#222222", text_color="#FFFFFF", fontsize=10)

    xs = [0.18, 0.50, 0.82]
    q_texts = [
        "Нравится писать код\nи решать алгоритмы?",
        "Тянет к визуалу,\nUX и творчеству?",
        "Интересны данные,\nлогика и статистика?"
    ]
    edge_labels = ["Путь кода", "Путь дизайна", "Путь данных"]

    for x, q_txt, e_lbl in zip(xs, q_texts, edge_labels):
        draw_arrow(0.5, 0.815, x, 0.705, e_lbl)
        draw_node(x, 0.65, 0.25, 0.08, q_txt, bg_color="#EAEAEA", text_color="#111111")

    act_texts = [
        "Выбор: Разработка ПО\nи архитектура систем",
        "Выбор: Прототипирование\nи визуальный стиль",
        "Выбор: Исследования,\nметрики и модели"
    ]
    for x, a_txt in zip(xs, act_texts):
        draw_arrow(x, 0.595, x, 0.485, "Да")
        draw_node(x, 0.43, 0.25, 0.08, a_txt, bg_color="#D6D6D6", text_color="#111111")

    spec_texts = [
        "СПЕЦИАЛИЗАЦИЯ:\nПРОГРАММИСТ\nИнт. ×1.3 | Упор. ×1.2",
        "СПЕЦИАЛИЗАЦИЯ:\nДИЗАЙНЕР\nКреат. ×1.4 | Упор. ×1.1",
        "СПЕЦИАЛИЗАЦИЯ:\nАНАЛИТИК\nИнт. ×1.4 | Упор. ×1.2"
    ]
    for x, s_txt in zip(xs, spec_texts):
        draw_arrow(x, 0.375, x, 0.245, "Итог")
        draw_node(x, 0.17, 0.26, 0.115, s_txt, bg_color="#3A3A3A", text_color="#FFFFFF", border_color="#111111", lw=2.0, fontsize=9.5)

    plt.tight_layout()
    plt.savefig(save_path, dpi=150, facecolor="#FFFFFF")
    plt.close(fig)
    print(f"🌳 Граф дерева решений (grayscale) сохранён в {save_path}")


@lru_cache(maxsize=None)
def calculate_xp(level: int) -> int:
    """Рассчитывает опыт для перехода на следующий уровень: XP = 100 * (уровень ^ 1.5)."""
    return round(100 * (level ** 1.5))


def show_xp_table(max_level: int = 10) -> None:
    """Выводит таблицу требуемого XP для уровней с 1 по max_level."""
    print("╔═════════╦════════════════════════╗")
    print("║ Уровень ║ Необходимо XP для апгр.║")
    print("╠═════════╬════════════════════════╣")
    for lvl in range(1, max_level + 1):
        xp_needed = calculate_xp(lvl)
        print(f"║ {lvl:^7} ║ {xp_needed:>22} ║")
    print("╚═════════╩════════════════════════╝")


if __name__ == "__main__":
    student = Student.load_from_json("data/student_profile.json")
    # Автоматически распределяем 20 учебных часов для максимизации XP и уровня
    student.optimize_study_hours(total_hours=20, apply_plan=True)
    print()
    student.show_skills()
    student.save_to_json("data/student_profile.json")
