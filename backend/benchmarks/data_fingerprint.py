"""Print a fingerprint of the columns the full-dataset benchmark reads, so a
copy downloaded elsewhere (e.g. on GitHub Actions) can be checked against the
file the published results were produced from. Formatting differences that
don't change the data (index columns, quoting, row order) don't change it.

    python benchmarks/data_fingerprint.py walmart Walmart_Sales.csv
"""
import hashlib
import sys

import pandas as pd

COLS = {
    "walmart": ["Store", "Date", "Weekly_Sales"],
    "avocado": ["Date", "region", "type", "Total Volume", "AveragePrice"],
}

kind, path = sys.argv[1], sys.argv[2]
df = pd.read_csv(path, usecols=COLS[kind])[COLS[kind]]
df = df.sort_values(COLS[kind]).reset_index(drop=True)
print(hashlib.sha256(df.to_csv(index=False, float_format="%.6f").encode()).hexdigest()[:16])
