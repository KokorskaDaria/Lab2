"""Tests for the functional warehouse analysis pipeline."""

from copy import deepcopy

import pytest

from core import (
    Record,
    apply_category_coefficient,
    build_pipeline,
    calculate_inventory_value,
    compose,
    filter_by_stock,
    normalize_names,
    reduce_stats,
    sort_by_value_desc,
    take_top,
)


def sample_records() -> list[Record]:
    return [
        {"id": 3, "name": "  mouse ", "category": "Electronics", "price": 100.0, "stock": 5},
        {"id": 2, "name": "desk", "category": "Furniture", "price": 50.0, "stock": 10},
        {"id": 1, "name": "laptop", "category": "Electronics", "price": 200.0, "stock": 5},
        {"id": 4, "name": "empty", "category": "Furniture", "price": 100.0, "stock": 2},
    ]


def test_top_n_and_sort_tie_breaker() -> None:
    result = build_pipeline(top_n=2, category="Electronics", factor=1.0, min_stock=5)(
        sample_records()
    )
    assert [record["id"] for record in result] == [1, 2]
    assert len(result) == 2


def test_coefficient_and_stock_filter() -> None:
    result = build_pipeline(top_n=3, category="Electronics", factor=1.2, min_stock=5)(
        sample_records()
    )
    assert [record["id"] for record in result] == [1, 3, 2]
    assert [record["adjusted_value"] for record in result] == [1200.0, 600.0, 500.0]


def test_no_mutation() -> None:
    records = sample_records()
    original = deepcopy(records)
    build_pipeline()(records)
    assert records == original


def test_reduce_aggregation() -> None:
    selected = build_pipeline(top_n=2, factor=1.2)(sample_records())
    assert reduce_stats(selected) == {"count": 2, "inventory_value": 1800.0, "avg_value": 900.0}


def test_reduce_empty_input() -> None:
    assert reduce_stats([]) == {"count": 0, "inventory_value": 0.0, "avg_value": 0.0}


def test_compose_order() -> None:
    combined = compose(
        take_top(1),
        sort_by_value_desc(),
        apply_category_coefficient("Electronics", 2.0),
        calculate_inventory_value(),
        normalize_names(),
    )
    result = combined(sample_records())
    assert result[0]["id"] == 1
    assert result[0]["adjusted_value"] == 2000.0


def test_pure_functions_are_repeatable() -> None:
    pipeline = build_pipeline()
    assert pipeline(sample_records()) == pipeline(sample_records())


def test_normalization_and_filter() -> None:
    transformed = normalize_names()(sample_records())
    filtered = filter_by_stock(5)(transformed)
    assert transformed[0]["name"] == "Mouse"
    assert len(filtered) == 3


def test_invalid_stock_and_price() -> None:
    records = sample_records()
    records[0]["stock"] = -1
    with pytest.raises(ValueError):
        calculate_inventory_value()(records)


def test_invalid_settings() -> None:
    with pytest.raises(ValueError):
        build_pipeline(top_n=-1)
    with pytest.raises(ValueError):
        build_pipeline(factor=-0.5)
    with pytest.raises(ValueError):
        build_pipeline(min_stock=-1)
