# ShopLane data quality report

- Raw rows: 5,120
- Clean rows: 4,962
- Rows removed: 158
- Duplicate order IDs remaining: 0
- Missing customer IDs remaining: 0
- Missing delivery days retained: 200
- Missing ratings (including invalid values set to missing): 752
- Missing prices: 9
- Missing quantities (invalid quantities set to missing): 5

## Validation

All programmed validation checks passed.

## Cleaning log

|   step | rule                                              |   rows_before |   rows_after |   changed | reason                                                                                     |
|-------:|:--------------------------------------------------|--------------:|-------------:|----------:|:-------------------------------------------------------------------------------------------|
|      1 | Drop duplicate order_id; keep first               |          5120 |         5000 |       120 | order_id identifies one order; repeated IDs are duplicate exports.                         |
|      2 | Trim and standardise city/category/payment labels |          5000 |         5000 |       450 | Equivalent labels are merged so grouping and charts are accurate.                          |
|      3 | Parse unit_price as numeric                       |          5000 |         5000 |         9 | Remove currency text/commas; unparseable or missing prices remain missing, not fabricated. |
|      4 | Parse ISO and DD/MM/YYYY dates                    |          5000 |         5000 |         0 | Explicit formats prevent day/month ambiguity; unparseable dates remain NaT.                |
|      5 | Drop rows missing customer_id                     |          5000 |         4962 |        38 | A customer key is required for customer-level analysis and relational joins.               |
|      6 | Set invalid quantity/rating to missing            |          4962 |         4962 |        19 | Quantity must be at least 1 and rating must be 1–5; invalid values are not guessed.        |
