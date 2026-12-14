"""Run every sql/*.sql file in order against data/mac.duckdb.
Files that end in a SELECT save their result to outputs/<file>.csv."""
import pathlib, duckdb
ROOT = pathlib.Path(__file__).resolve().parents[1]
(ROOT / "outputs").mkdir(exist_ok=True)
con = duckdb.connect(str(ROOT / "data" / "mac.duckdb"))
for f in sorted((ROOT / "sql").glob("*.sql")):
    res = con.execute(f.read_text())          # DuckDB runs every statement, returns the last result
    if res.description and res.description[0][0] not in ("Count", "Success"):
        df = res.df()
        df.to_csv(ROOT / "outputs" / f"{f.stem}.csv", index=False)
        print(f"\n== {f.name}\n{df.to_string(index=False)}")
con.execute(f"COPY (SELECT * FROM company_metrics) TO '{ROOT / 'outputs' / 'company_metrics.csv'}' (HEADER)")
