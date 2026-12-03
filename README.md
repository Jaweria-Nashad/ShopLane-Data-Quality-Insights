# ShopLane Data Quality & Insights Pipeline

This project implements the Module 2 TA Project requirements using `orders_raw.csv`.

## Project structure

```text
shoplane_project/
├── data/
│   ├── raw/orders_raw.csv        # original input; do not edit
│   └── clean/orders_clean.csv    # generated clean dataset
├── outputs/
│   ├── cleaning_log.csv
│   ├── quality_report.md
│   ├── summary_statistics.csv
│   ├── city_analysis.csv
│   ├── category_revenue.csv
│   ├── monthly_orders.csv
│   ├── findings.txt
│   └── *.png                    # charts
├── notebooks/
│   └── ShopLane_Project.ipynb
├── pipeline.py
├── analysis.py
├── app.py
├── requirements.txt
└── README.md
```

## 1. Install

Python 3.10+ is recommended.

```bash
python -m venv .venv
```

Activate it:
- Windows: `.venv\\Scripts\\activate`
- macOS/Linux: `source .venv/bin/activate`

Then install packages:

```bash
pip install -r requirements.txt
```

## 2. Run the cleaning pipeline

```bash
python pipeline.py
```

The script reads `data/raw/orders_raw.csv`, applies documented rules, validates the result, and writes:
- `data/clean/orders_clean.csv`
- `outputs/cleaning_log.csv`
- `outputs/quality_report.md`

The raw file is never overwritten.

## 3. Run analysis and create charts

```bash
python analysis.py
```

This writes summary tables, four charts and evidence-based findings into `outputs/`.

## 4. Launch the dashboard

```bash
streamlit run app.py
```

Use the city and category filters in the sidebar to explore the data.

## Cleaning decisions

1. Remove repeated `order_id` records, keeping the first record.
2. Trim and standardise city names; map LHR→Lahore, KHI→Karachi and ISB→Islamabad.
3. Standardise category labels and trim payment labels.
4. Convert `unit_price` from text/currency format to numeric. Missing/unparseable values remain missing.
5. Parse the two known date formats explicitly: `%Y-%m-%d` and `%d/%m/%Y`.
6. Drop rows without `customer_id`, because the customer key is required for customer-level analysis.
7. Set quantities below 1 and ratings outside 1–5 to missing rather than inventing replacements.
8. Retain missing delivery days and ratings. Do not infer values that are not present.
9. Calculate `order_value = quantity × unit_price`, plus `month` and `is_big`.

## Important interpretation limits

- The dataset is synthetic.
- Missing ratings may reflect customers who did not rate; rating averages describe available ratings only.
- Delivery/rating comparisons show association, not causation.
- Statistical outliers should be investigated, not automatically deleted.
- Revenue calculations exclude rows where quantity or unit price is missing.

## Validation

The pipeline checks unique order IDs, required customer IDs, valid quantities, valid rating ranges, non-negative prices and successfully parsed dates. The pipeline stops if a check fails.
