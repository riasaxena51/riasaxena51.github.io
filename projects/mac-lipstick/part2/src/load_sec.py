"""Flatten SEC XBRL company-facts JSON files into one long table (data/sec_facts.csv) and load DuckDB."""
import json, pathlib, csv
import duckdb

RAW = pathlib.Path(__file__).resolve().parents[1] / "data" / "raw"
OUT = RAW.parent / "sec_facts.csv"
TAGS = {
    "Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet",
    "CostOfRevenue", "CostOfGoodsAndServicesSold", "CostOfGoodsSold",
    "GrossProfit", "OperatingIncomeLoss", "SellingGeneralAndAdministrativeExpense",
    "InventoryNet", "NetIncomeLoss", "AdvertisingExpense", "MarketingAndAdvertisingExpense",
}

def main():
    rows = []
    for f in sorted(RAW.glob("*.json")):
        d = json.loads(f.read_text())
        ticker = f.stem
        for tag, body in d["facts"].get("us-gaap", {}).items():
            if tag not in TAGS:
                continue
            for unit, facts in body["units"].items():
                for x in facts:
                    rows.append([ticker, d["entityName"], tag, unit, x.get("start"), x["end"], x["val"],
                                 x.get("fy"), x.get("fp"), x.get("form"), x.get("filed"), x.get("frame")])
    with OUT.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["ticker", "company", "tag", "unit", "start", "end", "val", "fy", "fp", "form", "filed", "frame"])
        w.writerows(rows)
    con = duckdb.connect(str(RAW.parent / "mac.duckdb"))
    con.execute("CREATE OR REPLACE TABLE sec_facts AS SELECT * FROM read_csv_auto(?, header=true)", [str(OUT)])
    print(con.execute("SELECT ticker, count(*) FROM sec_facts GROUP BY 1 ORDER BY 1").fetchall())

if __name__ == "__main__":
    main()
