import contextlib
import io
import os
import statistics
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.student import Student


def run_strategies_monte_carlo(n_runs: int = 1000, days: int = 100) -> tuple:
    """Запускает симуляцию семестра n_runs раз для 3 стратегий и возвращает сырые данные и метаданные."""
    strategies = [
        {
            "short_name": "Программист",
            "label": "Стратегия 1: Программист (Инт +6, Креат +2, Упор +2)",
            "alloc": (6, 2, 2),
            "spec": "Программист",
            "color": "#1F1F1F",
            "hatch": "///"
        },
        {
            "short_name": "Дизайнер",
            "label": "Стратегия 2: Дизайнер (Инт +2, Креат +6, Упор +2)",
            "alloc": (2, 6, 2),
            "spec": "Дизайнер",
            "color": "#757575",
            "hatch": "..."
        },
        {
            "short_name": "Аналитик",
            "label": "Стратегия 3: Аналитик (Инт +3, Креат +3, Упор +4)",
            "alloc": (3, 3, 4),
            "spec": "Аналитик",
            "color": "#C7C7C7",
            "hatch": "xxx"
        }
    ]

    results = {}
    records = []

    with contextlib.redirect_stdout(io.StringIO()):
        for strat in strategies:
            final_levels = []
            for run_idx in range(1, n_runs + 1):
                sim_student = Student("Симуляция", 19)
                sim_student.log_event = lambda msg: None
                sim_student.allocate_points(*strat["alloc"])
                sim_student.choose_specialization(strat["spec"])
                sim_student.simulate_semester(days=days)

                final_levels.append(sim_student.level)
                records.append({
                    "run_id": run_idx,
                    "strategy": strat["short_name"],
                    "specialization": strat["spec"],
                    "final_level": sim_student.level,
                    "final_xp": sim_student.xp,
                    "intelligence": sim_student.stats["Интеллект"],
                    "creativity": sim_student.stats["Креативность"],
                    "perseverance": sim_student.stats["Упорство"]
                })

            results[strat["label"]] = final_levels

    return results, strategies, records


def compare_strategies_simulation(
    n_runs: int = 1000,
    days: int = 100,
    save_path: str = "assets/strategies_histogram.png"
) -> dict:
    """Строит гистограмму финальных уровней по 3 стратегиям в grayscale (Задание 24)."""
    print(f"📊 === СРАВНЕНИЕ СТРАТЕГИЙ ({n_runs} СИМУЛЯЦИЙ ПО {days} ДНЕЙ) ===")
    results, strategies, _ = run_strategies_monte_carlo(n_runs=n_runs, days=days)
    all_levels = [lvl for lvls in results.values() for lvl in lvls]

    for strat in strategies:
        lvls = results[strat["label"]]
        print(
            f"• {strat['label']}:\n"
            f"  Средний уровень: {statistics.mean(lvls):.2f} | Медиана: {statistics.median(lvls):.1f} | "
            f"Мин: {min(lvls)} | Макс: {max(lvls)}"
        )

    min_level = min(all_levels)
    max_level = max(all_levels)
    bins = np.arange(min_level - 0.5, max_level + 1.5, 1)

    fig, ax = plt.subplots(figsize=(10, 6), facecolor="#FFFFFF")
    ax.set_facecolor("#F8F8F8")

    data_series = [results[s["label"]] for s in strategies]
    labels = [s["label"] for s in strategies]
    colors = [s["color"] for s in strategies]

    _, _, bar_containers = ax.hist(
        data_series,
        bins=bins,
        label=labels,
        color=colors,
        edgecolor="#111111",
        linewidth=1.1,
        rwidth=0.82
    )

    for container, strat in zip(bar_containers, strategies):
        for patch in container:
            patch.set_hatch(strat["hatch"])

    ax.set_xticks(range(min_level, max_level + 1))
    ax.set_xlabel("Финальный уровень к концу семестра", fontsize=11, fontweight="bold", color="#111111")
    ax.set_ylabel(f"Количество симуляций (из {n_runs})", fontsize=11, fontweight="bold", color="#111111")
    ax.set_title(
        f"Распределение финальных уровней по 3 стратегиям ({n_runs} запусков, Grayscale)",
        fontsize=13, fontweight="bold", color="#111111", pad=14
    )
    ax.grid(axis="y", linestyle="--", linewidth=0.7, color="#BDBDBD")
    ax.legend(loc="upper right", frameon=True, facecolor="#FFFFFF", edgecolor="#888888", fontsize=9.5)
    ax.tick_params(colors="#222222")

    for spine in ax.spines.values():
        spine.set_color("#424242")

    plt.tight_layout()
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    plt.savefig(save_path, dpi=150, facecolor="#FFFFFF")
    plt.close(fig)
    print(f"📊 Гистограмма сравнения стратегий (grayscale) сохранена в {save_path}")
    return results


def export_simulations_to_csv(
    n_runs: int = 1000,
    days: int = 100,
    csv_path: str = "data/simulations.csv"
) -> pd.DataFrame:
    """Экспортирует результаты 1000 симуляций в CSV с помощью pandas (Задание 26)."""
    _, _, records = run_strategies_monte_carlo(n_runs=n_runs, days=days)
    df = pd.DataFrame(records)

    os.makedirs(os.path.dirname(csv_path), exist_ok=True)
    df.to_csv(csv_path, index=False, encoding="utf-8")

    print(f"💾 Результаты {len(df)} симуляций сохранены в {csv_path} через pandas!")
    print("\n--- Первые 5 строк simulations.csv ---")
    print(df.head())
    print("\n--- Сводная статистика по стратегиям (средний уровень) ---")
    print(df.groupby("strategy")["final_level"].agg(["count", "mean", "min", "max"]).round(2))
    return df


if __name__ == "__main__":
    export_simulations_to_csv(n_runs=1000, days=100, csv_path="data/simulations.csv")
