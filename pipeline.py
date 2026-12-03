from pathlib import Path
import logging
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw" / "orders_raw.csv"
CLEAN = ROOT / "data" / "clean" / "orders_clean.csv"
LOG = ROOT / "outputs" / "cleaning_log.csv"
REPORT = ROOT / "outputs" / "quality_report.md"

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

CITY_MAP = {
    "lhr": "Lahore", "khi": "Karachi", "isb": "Islamabad"
}

def parse_dates(series):
    """Parse the two date formats present in the source without guessing."""
    values = series.astype("string").str.strip()
    iso = pd.to_datetime(values, format="%Y-%m-%d", errors="coerce")
    dmy = pd.to_datetime(values, format="%d/%m/%Y", errors="coerce")
    return iso.fillna(dmy)

def clean_orders(raw):
    """Apply documented, repeatable ShopLane cleaning rules."""
    log = []
    def record(step, rule, before, after, changed, reason):
        log.append({
            "step": step, "rule": rule, "rows_before": before,
            "rows_after": after, "changed": changed, "reason": reason
        })

    df = raw.copy()
    n = len(df)

    # 1. Duplicate order IDs: keep the first exported record.
    before = len(df)
    df = df.drop_duplicates(subset="order_id", keep="first").copy()
    record(1, "Drop duplicate order_id; keep first", before, len(df),
           before-len(df), "order_id identifies one order; repeated IDs are duplicate exports.")

    # 2. Standardise city labels and category casing/whitespace.
    before = len(df)
    old_city = df["city"].copy()
    city = df["city"].astype("string").str.strip().str.casefold()
    city = city.replace(CITY_MAP)
    city = city.str.title()
    df["city"] = city
    changed_city = int((old_city.fillna("") != df["city"].fillna("")).sum())
    df["category"] = df["category"].astype("string").str.strip().str.title()
    df["payment"] = df["payment"].astype("string").str.strip()
    record(2, "Trim and standardise city/category/payment labels", before, len(df),
           changed_city, "Equivalent labels are merged so grouping and charts are accurate.")

    # 3. Convert price text to numeric; invalid or missing values become NaN.
    before = len(df)
    price_text = (df["unit_price"].astype("string")
                  .str.replace("Rs", "", regex=False)
                  .str.replace(",", "", regex=False)
                  .str.strip())
    df["unit_price"] = pd.to_numeric(price_text, errors="coerce")
    price_missing = int(df["unit_price"].isna().sum())
    record(3, "Parse unit_price as numeric", before, len(df), price_missing,
           "Remove currency text/commas; unparseable or missing prices remain missing, not fabricated.")

    # 4. Parse known date formats explicitly.
    before = len(df)
    df["order_date"] = parse_dates(df["order_date"])
    bad_dates = int(df["order_date"].isna().sum())
    record(4, "Parse ISO and DD/MM/YYYY dates", before, len(df), bad_dates,
           "Explicit formats prevent day/month ambiguity; unparseable dates remain NaT.")

    # 5. Drop rows without the required customer key.
    before = len(df)
    df = df.dropna(subset=["customer_id"]).copy()
    record(5, "Drop rows missing customer_id", before, len(df), before-len(df),
           "A customer key is required for customer-level analysis and relational joins.")

    # 6. Enforce domain limits without inventing replacement values.
    before = len(df)
    invalid_qty = int((pd.to_numeric(df["quantity"], errors="coerce") < 1).sum())
    df.loc[pd.to_numeric(df["quantity"], errors="coerce") < 1, "quantity"] = pd.NA
    invalid_rating = int((~df["rating"].isna() & ~df["rating"].between(1, 5)).sum())
    df.loc[~df["rating"].isna() & ~df["rating"].between(1, 5), "rating"] = pd.NA
    record(6, "Set invalid quantity/rating to missing", before, len(df),
           invalid_qty + invalid_rating,
           "Quantity must be at least 1 and rating must be 1–5; invalid values are not guessed.")

    # 7. Derived analytical fields.
    df["order_value"] = df["quantity"] * df["unit_price"]
    df["month"] = df["order_date"].dt.to_period("M").astype("string")
    df["is_big"] = df["order_value"] > 5000
    df = df.sort_values("order_id").reset_index(drop=True)
    return df, pd.DataFrame(log)

def validate(df):
    problems = []
    if df["order_id"].duplicated().any():
        problems.append("duplicate order_id")
    if df["customer_id"].isna().any():
        problems.append("missing customer_id")
    if (df["quantity"].dropna() < 1).any():
        problems.append("quantity below 1")
    if not df["rating"].dropna().between(1, 5).all():
        problems.append("rating outside 1-5")
    if (df["unit_price"].dropna() < 0).any():
        problems.append("negative unit_price")
    if df["order_date"].isna().any():
        problems.append("unparsed order_date")
    return problems

def main():
    if not RAW.exists():
        raise FileNotFoundError(f"Raw input not found: {RAW}")
    raw = pd.read_csv(RAW)
    logging.info("Loaded %d rows from untouched raw file", len(raw))
    clean, log = clean_orders(raw)
    problems = validate(clean)
    if problems:
        raise ValueError("Validation failed: " + "; ".join(problems))
    CLEAN.parent.mkdir(parents=True, exist_ok=True)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    clean.to_csv(CLEAN, index=False)
    log.to_csv(LOG, index=False)
    REPORT.write_text(
        "# ShopLane data quality report\n\n"
        f"- Raw rows: {len(raw):,}\n"
        f"- Clean rows: {len(clean):,}\n"
        f"- Rows removed: {len(raw)-len(clean):,}\n"
        f"- Duplicate order IDs remaining: {clean.order_id.duplicated().sum()}\n"
        f"- Missing customer IDs remaining: {clean.customer_id.isna().sum()}\n"
        f"- Missing delivery days retained: {clean.delivery_days.isna().sum()}\n"
        f"- Missing ratings (including invalid values set to missing): {clean.rating.isna().sum()}\n"
        f"- Missing prices: {clean.unit_price.isna().sum()}\n"
        f"- Missing quantities (invalid quantities set to missing): {clean.quantity.isna().sum()}\n\n"
        "## Validation\n\n"
        "All programmed validation checks passed.\n\n"
        "## Cleaning log\n\n" + log.to_markdown(index=False) + "\n",
        encoding="utf-8"
    )
    logging.info("Saved %d clean rows to %s", len(clean), CLEAN)
    logging.info("Validation passed. Cleaning log: %s", LOG)

if __name__ == "__main__":
    main()
