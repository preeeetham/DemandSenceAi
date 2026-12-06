# Data

| File | What it is |
|---|---|
| `dmart_daily_by_category.csv` | DMart POS sales (`DMart_sample_data.csv`, 1,000,000 transactions) totalled per day and product category: `Quantity` and `Total` (revenue). Customer names and all other columns removed. Every DMart series in the full-dataset benchmark (whole store and each category, quantity and revenue) comes out identical from this file and from the raw file, under both v0.1 and v0.2. Used by `.github/workflows/benchmark-v01-dmart.yml`. |
