"""Pure functional pipeline for warehouse inventory analysis (variant 7)."""

from __future__ import annotations

from functools import reduce
from typing import Callable, NotRequired, TypedDict


class Record(TypedDict):
    id: int
    name: str
    category: str
    price: float
    stock: int
    inventory_value: NotRequired[float]
    adjusted_value: NotRequired[float]


class Stats(TypedDict):
    count: int
    inventory_value: float
    avg_value: float


Transform = Callable[[list[Record]], list[Record]]


def compose(*functions: Transform) -> Transform:
    """Compose transformations from right to left: compose(f, g)(x) = f(g(x))."""

    def composed(records: list[Record]) -> list[Record]:
        result = records
        for function in reversed(functions):
            result = function(result)
        return result

    return composed


def normalize_names() -> Transform:
    """Create copies of records with normalized product names."""
    def normalize(record: Record) -> Record:
        return {**record, "name": record["name"].strip().title()}

    return lambda records: list(map(normalize, records))


def calculate_inventory_value() -> Transform:
    """Add inventory_value = price * stock without changing input records."""

    def transform(records: list[Record]) -> list[Record]:
        for record in records:
            if record["price"] < 0 or record["stock"] < 0:
                raise ValueError("Price and stock must not be negative")
        def with_value(record: Record) -> Record:
            return {
                **record,
                "inventory_value": round(record["price"] * record["stock"], 2),
            }

        return list(map(with_value, records))

    return transform


def apply_category_coefficient(category: str, factor: float) -> Transform:
    """Apply a multiplier only to products from the chosen category."""
    if factor < 0:
        raise ValueError("Coefficient must not be negative")

    def transform(records: list[Record]) -> list[Record]:
        return [
            {
                **record,
                "adjusted_value": round(
                    record["inventory_value"]
                    * (factor if record["category"] == category else 1.0),
                    2,
                ),
            }
            for record in records
        ]

    return transform


def filter_by_stock(min_stock: int) -> Transform:
    """Keep products with stock greater than or equal to min_stock."""
    if min_stock < 0:
        raise ValueError("Minimum stock must not be negative")
    return lambda records: list(filter(lambda record: record["stock"] >= min_stock, records))


def sort_by_value_desc() -> Transform:
    """Sort by adjusted value descending, then id ascending on ties."""
    return lambda records: sorted(
        records, key=lambda record: (-record["adjusted_value"], record["id"])
    )


def take_top(n: int) -> Transform:
    """Return the first n items in a new list."""
    if n < 0:
        raise ValueError("Top-N must not be negative")
    return lambda records: records[:n]


def build_pipeline(
    top_n: int = 3,
    category: str = "Electronics",
    factor: float = 1.1,
    min_stock: int = 5,
) -> Transform:
    """Build a reusable, pure pipeline of independent transformations."""
    return compose(
        take_top(top_n),
        sort_by_value_desc(),
        filter_by_stock(min_stock),
        apply_category_coefficient(category, factor),
        calculate_inventory_value(),
        normalize_names(),
    )


def reduce_stats(records: list[Record]) -> Stats:
    """Aggregate the selected records' adjusted inventory value using reduce."""
    initial: Stats = {"count": 0, "inventory_value": 0.0, "avg_value": 0.0}

    def accumulate(stats: Stats, record: Record) -> Stats:
        return {
            "count": stats["count"] + 1,
            "inventory_value": stats["inventory_value"] + record["adjusted_value"],
            "avg_value": 0.0,
        }

    totals = reduce(accumulate, records, initial)
    total = round(totals["inventory_value"], 2)
    count = totals["count"]
    return {
        "count": count,
        "inventory_value": total,
        "avg_value": round(total / count, 2) if count else 0.0,
    }
