import subprocess
import sys

STEPS = [
    "src/fetch_deals_sales.py",
    "src/clean_deals.py",
    "src/load_deals.py",
    "src/clean_sales.py",
    "src/load_sales.py",
]

for step in STEPS:
    print(f"--- Running {step}")
    subprocess.run([sys.executable, step], check=True)

print("Pipeline finished.")