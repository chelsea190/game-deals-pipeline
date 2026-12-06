from pathlib import Path

import duckdb

clean_dir = Path("data/clean/wikipedia")
latest_file = sorted(clean_dir.glob("best_selling_*.parquet"))[-1]
print(f"Loading {latest_file}")

con = duckdb.connect("data/games.duckdb")

con.execute(f"""
    CREATE OR REPLACE TABLE stg_sales AS
    SELECT * FROM read_parquet('{latest_file.as_posix()}')
""")

print(con.sql("DESCRIBE stg_sales"))
print(con.sql("SELECT COUNT(*) AS row_count FROM stg_sales"))

con.execute("""
    CREATE TABLE IF NOT EXISTS sales_history AS
    SELECT *, CURRENT_TIMESTAMP AS loaded_at
    FROM stg_sales
    WHERE 1 = 0
""")

con.execute("""
INSERT INTO sales_history
SELECT s.*, CURRENT_TIMESTAMP 
FROM stg_sales s
WHERE NOT EXISTS (
    SELECT 1
    FROM sales_history h
    WHERE h.title = s.title
    AND h.sales_millions = s.sales_millions  
)
""")

print(con.sql("SELECT title , sales_millions, ROUND(release_year,0) AS release_year  FROM sales_history WHERE release_year <= 2015"))
print(con.sql("DESCRIBE sales_history"))
con.close()


