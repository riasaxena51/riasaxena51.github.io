"""Step 1: download SEC XBRL company facts for each company into data/raw/.
The SEC asks for a User-Agent with your name and email."""
import pathlib, time, urllib.request

CIKS = {"EL": 1001250, "ULTA": 1403568, "ELF": 1600033, "COTY": 1024305, "TGT": 27419, "CASY": 726958}
UA = "Your Name your.email@example.com"   # replace with your own before running
RAW = pathlib.Path(__file__).resolve().parents[1] / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
for ticker, cik in CIKS.items():
    url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    (RAW / f"{ticker}.json").write_bytes(urllib.request.urlopen(req).read())
    print("saved", ticker)
    time.sleep(0.2)   # stay well under the SEC's 10 requests/second limit
