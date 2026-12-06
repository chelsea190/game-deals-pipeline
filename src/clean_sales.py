import re
from pathlib import Path

import pandas as pd


def to_snake_case(name):
    name = name.replace("(s)", "s")
    name = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    name = re.sub(r"[^a-zA-Z0-9]+", "_", name)
    return name.strip("_").lower()


raw_dir = Path("data/raw/wikipedia")
latest_file = sorted(raw_dir.glob("best_selling_*.csv"))[-1]
print(f"Reading {latest_file}")

sales = pd.read_csv(latest_file, encoding="utf-8")

# Issue 9: remove footnote markers like [a] and [17], then trim spaces
for col in ["Rank", "Title", "Release year"]:
    sales[col] = sales[col].astype(str).str.replace(r"\[.*?\]", "", regex=True).str.strip()

# Issue 10: Rank and Release year as numbers
sales["Rank"] = pd.to_numeric(sales["Rank"], errors="coerce")
sales["Release year"] = pd.to_numeric(sales["Release year"], errors="coerce")

# Issue 11: "None" on Wikipedia means no series, not unknown
sales["Series"] = sales["Series"].fillna("Standalone")

# Issue 12: drop the footnote column and standardise names
sales = sales.drop(columns=["Ref."])
sales.columns = [to_snake_case(col) for col in sales.columns]

print("Columns:", sales.columns.tolist())
print("Missing values:", sales.isna().sum().to_dict())

# Save the clean file, named after the raw file it came from
clean_dir = Path("data/clean/wikipedia")
clean_dir.mkdir(parents=True, exist_ok=True)
clean_file = clean_dir / f"{latest_file.stem}.parquet"
sales.to_parquet(clean_file, index=False)
print(f"Saved {clean_file}")

# Validate: read it back and check rows and types survived
check = pd.read_parquet(clean_file)
print("Rows saved:", len(check))
print(check.dtypes)