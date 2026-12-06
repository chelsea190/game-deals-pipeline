from pathlib import Path

import duckdb

clean_dir = Path("data/clean/cheapshark")
latest_file = sorted(clean_dir.glob("deals_*.parquet"))[-1]
print(f"Loading {latest_file}")

con = duckdb.connect("data/games.duckdb")

con.execute(f"""
    CREATE OR REPLACE TABLE stg_deals AS
    SELECT * FROM read_parquet('{latest_file.as_posix()}')
""")

print(con.sql("DESCRIBE stg_deals"))
print(con.sql("SELECT COUNT(*) AS row_count FROM stg_deals"))

con.execute("""
    CREATE TABLE IF NOT EXISTS deals_history AS
    SELECT *, CURRENT_TIMESTAMP AS loaded_at
    FROM stg_deals
    WHERE 1 = 0
""")

con.execute("""
INSERT INTO deals_history
SELECT s.*, CURRENT_TIMESTAMP
FROM stg_deals s
WHERE NOT EXISTS (
    SELECT 1
    FROM deals_history h
    WHERE h.deal_id = s.deal_id
      AND h.last_change = s.last_change
)
""")


con.close()