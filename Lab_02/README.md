# Лабораторна робота №2 — Функціональне програмування

**Тема:** функції вищого порядку, `lambda`, композиція, `map` / `filter` / `reduce`.  
**Варіант 7:** аналіз товарів складу.

Програма обробляє записи `id`, `name`, `category`, `price`, `stock` без зміни вхідних даних. Обчислює `inventory_value = price × stock`, застосовує коефіцієнт до вибраної категорії (`adjusted_value`), відбирає товари за мінімальним залишком, сортує за скоригованою вартістю за спаданням (за рівності — `id` за зростанням), формує Top-N. Окрема `reduce`-агрегація для вибраних Top-N повертає `count`, `inventory_value` (суму скоригованої вартості) та `avg_value` (середню скориговану вартість).

Використані `map`, `filter`, `lambda`, генератор списку, `sorted`, `reduce` і `compose`. Трансформації чисті; увесь I/O винесений у `app.py`.

## Структура

```text
Lab_02/
├── main.py                # точка входу, викликає app.main()
├── core.py                # чистий конвеєр та reduce-агрегація
├── app.py                 # CLI, читання JSON, друк результату
├── sample_data.json       # демонстраційні товари
├── tests/
│   └── test_core.py       # pytest-тести
├── README.md
├── requirements.txt
├── pyproject.toml         # black, ruff, mypy
└── report/                # місце для PDF-звіту
```

## Встановлення та запуск (Windows)

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python main.py
```

Альтернативний запуск із параметрами:

```powershell
python main.py --top 2 --boost-category Electronics --factor 1.2 --min-stock 5
python main.py --data sample_data.json --top 3
python app.py --top 3
```

Параметри: `--top` — максимальна кількість у рейтингу; `--boost-category` — категорія підвищення; `--factor` — її коефіцієнт; `--min-stock` — мінімальний залишок; `--data` — JSON-файл.

## Перевірка

```powershell
python -m pytest -q
python -m black --check .
python -m ruff check .
python -m mypy .
```

## Особливості

- Значення коефіцієнта та ціни умовні, використані для демонстрації.
- У звітності агрегуються **саме товари, що потрапили в Top-N**.
- Порожня вибірка повертає нулі для усіх трьох статистичних показників.
- `report/` містить `.gitkeep`, доки ви не додасте власний PDF.
