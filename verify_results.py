"""Пересчет сохраненных eval-метрик без сети и API-ключа."""
import json
from collections import Counter
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent / "results"


def load_results(name, expected_cases):
    rows = [
        json.loads(line)
        for line in (ROOT / name).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    actual = Counter((row["case"], row["attempt"]) for row in rows)
    expected = Counter((case, attempt) for case in expected_cases for attempt in range(1, 4))
    if actual != expected:
        raise ValueError(f"Неполный набор или дубликаты: {name}")
    if any(type(row["success"]) is not bool for row in rows):
        raise ValueError(f"Некорректное поле success: {name}")
    return rows


def summarize(name, rows):
    successes = sum(row["success"] for row in rows)
    tokens = [row["tokens"] for row in rows if row["tokens"] is not None]
    print(f"\n{name}:")
    print(f"  Успех: {successes}/{len(rows)} ({successes / len(rows):.2%})")
    print(f"  Среднее время: {mean(row['time'] for row in rows):.2f} сек.")
    print(f"  Среднее число токенов: {mean(tokens):.2f} ({len(tokens)}/{len(rows)} записей)")


def main():
    selected = [5, 6, 10, 12, 13, 19, 23]
    baseline = load_results("eval_results.jsonl", range(1, 26))
    improved = load_results("improved_results.jsonl", selected)
    baseline_selected = [row for row in baseline if row["case"] in selected]
    summarize("Исходный eval", baseline)
    summarize("Исходный eval, только 7 кейсов", baseline_selected)
    summarize("Повторный eval, те же 7 кейсов", improved)
    print("\nКейс | до | после")
    for case in selected:
        before = sum(row["success"] for row in baseline_selected if row["case"] == case)
        after = sum(row["success"] for row in improved if row["case"] == case)
        print(f"{case:4} | {before}/3 | {after}/3")


if __name__ == "__main__":
    main()
