MAC convenience-retail entry analysis (Part 2), by Ria Saxena

Run in order from this folder:
  pip install duckdb pandas openpyxl
  python src/fetch_sec.py     # downloads 10-K data from the SEC (set your name/email in the file first)
  python src/load_sec.py      # flattens the JSON into data/sec_facts.csv and loads DuckDB
  python src/run_sql.py       # runs sql/01-03, saves outputs/*.csv
  python src/build_model.py   # builds outputs/MAC_Convenience_Entry_Model.xlsx

Open the .xlsx in Excel to see calculated values (formulas recalculate on open).
Change Inputs!B21 to 1, 2 or 3 to switch scenario on the Model sheet.
