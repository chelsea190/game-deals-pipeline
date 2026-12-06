import json
from datetime import datetime, timezone
from pathlib import Path
import hashlib

from io import StringIO


import pandas as pd


import requests

URL = "https://www.cheapshark.com/api/1.0/deals"
HEADERS = {"User-Agent": "gozie-game-deals-portfolio/0.1"}
PARAMS = {"pageNumber": 0, "pageSize": 60}
raw_dir = Path("data/raw/cheapshark")
raw_dir.mkdir(parents=True, exist_ok=True)


def fingerprint(text):
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


response = requests.get(URL, headers=HEADERS, params=PARAMS, timeout=30)
response.raise_for_status()

deals = response.json()
print(f"Got {len(deals)} deals")
new_json = json.dumps(deals, indent=2)

previous_files = sorted(raw_dir.glob("deals_*.json"))
if previous_files:
    old_json = previous_files[-1].read_text(encoding="utf-8")
    if fingerprint(new_json) == fingerprint(old_json):
        print("No change since last run. Nothing saved.")
        raise SystemExit(0)

timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
out_file = raw_dir / f"deals_{timestamp}.json"
out_file.write_text(new_json, encoding="utf-8")
print(f"Change detected. Saved {out_file}")


URL = "https://en.wikipedia.org/wiki/List_of_best-selling_video_games"
HEADERS = {"User-Agent": "gozie-game-deals-portfolio/0.1"}
raw_dir = Path("data/raw/wikipedia")
raw_dir.mkdir(parents=True, exist_ok=True)


def fingerprint(text):
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()

response = requests.get(URL, headers=HEADERS, timeout=30)
response.raise_for_status()

tables = pd.read_html(StringIO(response.text))
sales = tables[1]   
new_csv = sales.to_csv(index=False)

previous_files = sorted(raw_dir.glob("best_selling_*.csv"))
if previous_files:
    old_csv = previous_files[-1].read_text(encoding="utf-8")
    if fingerprint(new_csv) == fingerprint(old_csv):
        print("No change since last run. Nothing saved.")
        raise SystemExit(0)

timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
(raw_dir / f"best_selling_{timestamp}.html").write_text(response.text, encoding="utf-8")
(raw_dir / f"best_selling_{timestamp}.csv").write_text(new_csv, encoding="utf-8")
print(f"Change detected. Saved best_selling_{timestamp}")