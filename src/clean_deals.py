import json
from os import mkdir
from pathlib import Path
from datetime import datetime, timezone

import pandas as pd
import re
import requests

raw_dir = Path("data/raw/cheapshark")
latest_file = sorted(raw_dir.glob("deals_*.json"))[-1]
print(f"Reading {latest_file}")

with open(latest_file, encoding="utf-8") as f:
    raw = json.load(f)

deals = pd.DataFrame(raw)

# Issue 1: prices stored as text
deals["salePrice"] = pd.to_numeric(deals["salePrice"], errors="coerce")
deals["normalPrice"] = pd.to_numeric(deals["normalPrice"], errors="coerce")
print("Missing prices:", deals[["salePrice", "normalPrice"]].isna().sum().sum())

# Issue 2: dates stored as Unix seconds
deals["releaseDate"] = pd.to_datetime(deals["releaseDate"], unit="s", utc=True)
deals["lastChange"] = pd.to_datetime(deals["lastChange"], unit="s", utc=True)

# Issue 3: 1970 means "unknown release date"
print("1970 dates before fix:", (deals["releaseDate"].dt.year == 1970).sum())
deals["releaseDate"] = deals["releaseDate"].mask(deals["releaseDate"].dt.year == 1970, pd.NaT)
print("1970 dates after fix:", (deals["releaseDate"].dt.year == 1970).sum())
print("Missing release dates:", deals["releaseDate"].isna().sum())


print("Columns:", deals.columns.tolist())

# Issue 4: inconsistent column names
def to_snake_case(name):
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name).lower()

deals.columns = [to_snake_case(col) for col in deals.columns]
print("Columns after rename:", deals.columns.tolist())
print("Columns after rename:", deals.columns.tolist())

print(deals.dtypes)


print(deals[["internal_name", "deal_id", "store_id", "savings","metacritic_score"]].head())

# Issue 5: ratings stored as text, zeros mean "unknown"
deals["metacritic_score"] = pd.to_numeric(deals["metacritic_score"], errors="coerce")
deals["steam_rating_percent"] = pd.to_numeric(deals["steam_rating_percent"], errors="coerce")
deals["steam_rating_count"] = pd.to_numeric(deals["steam_rating_count"], errors="coerce")
deals["deal_rating"] = pd.to_numeric(deals["deal_rating"], errors="coerce")
deals["savings"] = pd.to_numeric(deals["savings"], errors="coerce")
deals["is_on_sale"] = deals["is_on_sale"].astype(bool)

print("is_on_sale counts:", deals["is_on_sale"].value_counts().to_dict())
print("Missing ratings:", deals[["metacritic_score", "steam_rating_percent", "steam_rating_count", "deal_rating"]].isna().sum().to_dict())


print(deals[["internal_name", "store_id","deal_id","savings","metacritic_score","is_on_sale"]].head())


score_cols = ["metacritic_score", "steam_rating_percent", "steam_rating_count"]
print("Zeros per column:", (deals[score_cols] == 0).sum().to_dict())

# Issue 6: zeros in ratings columns mean "unknown"
deals["steam_rating_percent"] = deals["steam_rating_percent"].mask(deals["steam_rating_percent"] == 0)
deals["metacritic_score"] = deals["metacritic_score"].mask(deals["metacritic_score"] == 0)


print("Zeros per column after fix:", (deals[score_cols] == 0).sum().to_dict())
print(deals[["metacritic_score", "steam_rating_percent", "steam_rating_count"]].dtypes)

# Issue 7: duplicate deals
print("Rows before drop_duplicates:", len(deals))
print("Duplicates to remove:", deals.duplicated(subset=["deal_id"]).sum())
deals = deals.drop_duplicates(subset=["deal_id"], keep = "first")
print("Rows after drop_duplicates:", len(deals))
print("Duplicates left:", deals.duplicated(subset=["deal_id"]).sum())


# Save cleaned data
timestamp = datetime.now().strftime("%Y%m%dT%H%M%SZ")
clean_file = Path("data/clean/cheapshark")
clean_file.mkdir(parents=True, exist_ok=True)
clean_file = clean_file / f"deals_{latest_file.stem}.parquet"
deals.to_parquet(clean_file, index=False)
print(f"Saved cleaned data to {clean_file}")

check = pd.read_parquet(clean_file)
print("Rows", len(check))
print(check.dtypes)

