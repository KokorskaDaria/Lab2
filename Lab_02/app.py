"""I/O shell and command-line interface for the warehouse analysis."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import cast

from core import Record, Stats, build_pipeline, reduce_stats


SAMPLE_DATA = Path(__file__).with_name("sample_data.json")


def load_records(path: Path) -> list[Record]:
    """Read JSON data (an I/O operation deliberately outside core.py)."""
    with path.open(encoding="utf-8") as handle:
        data: object = json.load(handle)
    if not isinstance(data, list) or any(not isinstance(item, dict) for item in data):
        raise ValueError("JSON must contain a list of product objects")
    for item in data:
        if not all(key in item for key in ("id", "name", "category", "price", "stock")):
            raise ValueError("Each product needs id, name, category, price and stock")
    return cast(list[Record], data)


def render_report(records: list[Record], stats: Stats) -> None:
    """Print the selected products and summary (side effects isolated here)."""
    print("=== АНАЛІЗ ТОВАРІВ СКЛАДУ | ВАРІАНТ 7 ===")
    for position, item in enumerate(records, start=1):
        print(
            f"{position}. #{item['id']} {item['name']} | {item['category']} | "
            f"ціна: {item['price']:.2f} грн | залишок: {item['stock']} шт. | "
            f"вартість: {item['inventory_value']:.2f} грн | "
            f"скоригована: {item['adjusted_value']:.2f} грн"
        )
    print(f"Кількість товарів у Top-N: {stats['count']}")
    print(f"Загальна скоригована вартість: {stats['inventory_value']:.2f} грн")
    print(f"Середня скоригована вартість: {stats['avg_value']:.2f} грн")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="ЛР №2, варіант 7: аналіз товарів складу"
    )
    parser.add_argument("--data", type=Path, default=SAMPLE_DATA, help="Шлях до JSON")
    parser.add_argument("--top", type=int, default=3, help="Кількість товарів у Top-N")
    parser.add_argument("--boost-category", default="Electronics", help="Категорія")
    parser.add_argument("--factor", type=float, default=1.1, help="Коефіцієнт категорії")
    parser.add_argument("--min-stock", type=int, default=5, help="Мінімальний залишок")
    args = parser.parse_args()

    try:
        records = load_records(args.data)
        pipeline = build_pipeline(args.top, args.boost_category, args.factor, args.min_stock)
        selected = pipeline(records)
        render_report(selected, reduce_stats(selected))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"Помилка: {exc}\n")


if __name__ == "__main__":
    main()
