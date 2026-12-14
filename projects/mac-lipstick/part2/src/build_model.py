"""Builds outputs/MAC_Convenience_Entry_Model.xlsx: a formula-driven Year 1-3 scenario model."""
import pathlib, pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment

ROOT = pathlib.Path(__file__).resolve().parents[1]
bench = pd.read_csv(ROOT / "outputs" / "03_latest_benchmark.csv")
el = bench.set_index("ticker").loc["EL"]

F = "Arial"
BLUE = Font(name=F, color="0000FF"); BLACK = Font(name=F); BOLD = Font(name=F, bold=True)
GREEN = Font(name=F, color="008000")
HEAD = Font(name=F, bold=True, color="FFFFFF"); HFILL = PatternFill("solid", fgColor="1C2541")
KEY = PatternFill("solid", fgColor="FFFF00")
thin = Side(style="thin", color="BBBBBB")

wb = Workbook()
# ---------------- Inputs ----------------
ws = wb.active; ws.title = "Inputs"
ws.column_dimensions["A"].width = 52
for c in "BCD": ws.column_dimensions[c].width = 14
ws.column_dimensions["E"].width = 70
ws["A1"] = "MAC convenience-retail entry: assumptions"; ws["A1"].font = Font(name=F, bold=True, size=13)
ws["A2"] = "Blue = input you can change. Yellow = key assumption. Sources in column E."; ws["A2"].font = Font(name=F, italic=True)
for i, h in enumerate(["Assumption", "Low", "Base", "High", "Source / note"], start=1):
    c = ws.cell(row=4, column=i, value=h); c.font = HEAD; c.fill = HFILL
rows = [
    ("Stores carrying MAC, Year 1", 500, 1500, 3000, "Assumption. 0.3% to 2% of the 151,975 U.S. convenience stores (NACS/NIQ TDLinx, Dec 31 2025). A premium brand would start in urban and travel locations.", "#,##0", True),
    ("Store count multiplier, Year 2 (x Year 1)", 1.0, 1.5, 2.0, "Assumption: rollout if the pilot works.", "0.0x", False),
    ("Store count multiplier, Year 3 (x Year 1)", 1.0, 2.0, 3.0, "Assumption.", "0.0x", False),
    ("Lipstick units sold per store per week (steady state)", 0.5, 1.0, 1.5, "Assumption. Check row 'MAC as % of store HBC sales' on the Model sheet: base case is about 6% of an average store's health & beauty sales.", "0.00", True),
    ("Sell-through ramp, Year 1 (% of steady state)", 0.6, 0.7, 0.8, "Assumption: new placement takes time to build awareness.", "0%", False),
    ("Sell-through ramp, Year 2", 0.85, 0.9, 0.95, "Assumption.", "0%", False),
    ("Sell-through ramp, Year 3", 1.0, 1.0, 1.0, "Assumption.", "0%", False),
    ("Shelf price per lipstick ($)", 25, 25, 25, "MAC M·A·Cximal Silky Matte Lipstick, $25.00 on maccosmetics.com (checked Dec 2026).", "$#,##0.00", False),
    ("Retailer gross margin on health & beauty", 0.52, 0.52, 0.52, "NACS: average HBC profit margin above 52% (via CStore Decisions); 51.95% in 2022 (via C-Store News).", "0.0%", True),
    ("MAC gross margin on its own net sales", float(el.gross_margin_pct) / 100, float(el.gross_margin_pct) / 100, float(el.gross_margin_pct) / 100,
        f"Estée Lauder consolidated gross margin, fiscal year ending June {int(el.latest_fy)} (SEC 10-K via XBRL, sql/03_latest_benchmark.sql).", "0.0%", False),
    ("Advertising & promotion, % of channel sales", 0.28, 0.25, 0.22, "Benchmarked on e.l.f. (22.1%) and Coty (27.7%) latest fiscal years (SEC XBRL). Estée Lauder does not tag advertising separately.", "0.0%", False),
    ("Display fixture cost per new store ($, one-time)", 400, 300, 250, "Assumption, no public source. Covers a small counter unit and testers.", "$#,##0", True),
    ("Cannibalization (share of units that would have sold elsewhere)", 0.30, 0.20, 0.10, "Assumption: some buyers would otherwise buy at Ulta, Macy's or MAC stores.", "0%", True),
    ("Estée Lauder total net sales ($M), latest fiscal year", float(el.revenue_musd), float(el.revenue_musd), float(el.revenue_musd),
        f"SEC 10-K, fiscal year ending June {int(el.latest_fy)}. Used only for scale.", "#,##0", False),
    ("Average health & beauty sales per convenience store per year ($)", 20358, 20358, 20358, "NACS State of the Industry, 2020 data (via NACS Daily, Aug 2021). Used as a sanity check.", "$#,##0", False),
]
for r, (lab, lo, ba, hi, src, fmt, key) in enumerate(rows, start=5):
    ws.cell(row=r, column=1, value=lab).font = BLACK
    for col, v in zip((2, 3, 4), (lo, ba, hi)):
        c = ws.cell(row=r, column=col, value=v); c.font = BLUE; c.number_format = fmt
        if key: c.fill = KEY
    s = ws.cell(row=r, column=5, value=src); s.font = Font(name=F, size=9); s.alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[r].height = 30
NAMES = {lab: r for r, (lab, *_rest) in enumerate(rows, start=5)}
ws.cell(row=21, column=1, value="Scenario shown on Model sheet (1 = Low, 2 = Base, 3 = High)").font = BOLD
c = ws.cell(row=21, column=2, value=2); c.font = BLUE; c.fill = KEY

# ---------------- Model ----------------
m = wb.create_sheet("Model")
m.column_dimensions["A"].width = 46
for c in "BCDE": m.column_dimensions[c].width = 16
m["A1"] = "Year 1-3 channel model"; m["A1"].font = Font(name=F, bold=True, size=13)
m["A2"] = '="Scenario: "&CHOOSE(Inputs!$B$21,"Low","Base","High")'; m["A2"].font = Font(name=F, italic=True)
for i, h in enumerate(["($ unless noted)", "Year 1", "Year 2", "Year 3", "3-year total"], start=1):
    c = m.cell(row=4, column=i, value=h); c.font = HEAD; c.fill = HFILL

def inp(label):  # picks the chosen scenario column on Inputs
    r = NAMES[label]
    return f"CHOOSE(Inputs!$B$21,Inputs!$B${r},Inputs!$C${r},Inputs!$D${r})"

L = {k: k for k in NAMES}
lines = [
    ("Stores carrying MAC", [f"={inp('Stores carrying MAC, Year 1')}",
                             f"=B5*{inp('Store count multiplier, Year 2 (x Year 1)')}",
                             f"=B5*{inp('Store count multiplier, Year 3 (x Year 1)')}"], "#,##0", None),
    ("New stores opened this year", ["=B5", "=MAX(C5-B5,0)", "=MAX(D5-C5,0)"], "#,##0", "SUM"),
    ("Sell-through vs steady state", [f"={inp('Sell-through ramp, Year 1 (% of steady state)')}",
                                      f"={inp('Sell-through ramp, Year 2')}", f"={inp('Sell-through ramp, Year 3')}"], "0%", None),
    ("Units sold", [f"={col}5*{inp('Lipstick units sold per store per week (steady state)')}*52*{col}7" for col in "BCD"], "#,##0", "SUM"),
    ("Shopper spend at shelf price", [f"={col}8*{inp('Shelf price per lipstick ($)')}" for col in "BCD"], "$#,##0", "SUM"),
    ("MAC net sales (after retailer margin)", [f"={col}9*(1-{inp('Retailer gross margin on health & beauty')})" for col in "BCD"], "$#,##0", "SUM"),
    ("Less: cannibalized sales", [f"=-{col}10*{inp('Cannibalization (share of units that would have sold elsewhere)')}" for col in "BCD"], "$#,##0;($#,##0);-", "SUM"),
    ("Incremental net sales", [f"={col}10+{col}11" for col in "BCD"], "$#,##0", "SUM"),
    ("Gross profit on incremental sales", [f"={col}12*{inp('MAC gross margin on its own net sales')}" for col in "BCD"], "$#,##0", "SUM"),
    ("Advertising & promotion", [f"=-{col}10*{inp('Advertising & promotion, % of channel sales')}" for col in "BCD"], "$#,##0;($#,##0);-", "SUM"),
    ("Display fixtures for new stores", [f"=-{col}6*{inp('Display fixture cost per new store ($, one-time)')}" for col in "BCD"], "$#,##0;($#,##0);-", "SUM"),
    ("Channel contribution", [f"={col}13+{col}14+{col}15" for col in "BCD"], "$#,##0;($#,##0);-", "SUM"),
    ("", ["", "", ""], None, None),
    ("Growth in MAC net sales vs prior year", ['="n/a (launch year)"', "=C10/B10-1", "=D10/C10-1"], "0.0%", None),
    ("Contribution margin (% of MAC net sales)", [f"=IFERROR({col}16/{col}10,0)" for col in "BCD"], "0.0%", None),
    ("Incremental sales as % of Estée Lauder net sales", [f"={col}12/({inp('Estée Lauder total net sales ($M), latest fiscal year')}*1000000)" for col in "BCD"], "0.000%", None),
    ("MAC as % of an average store's health & beauty sales", [f"=IFERROR({col}9/{col}5/{inp('Average health & beauty sales per convenience store per year ($)')},0)" for col in "BCD"], "0.0%", None),
]
for r, (lab, fs, fmt, tot) in enumerate(lines, start=5):
    a = m.cell(row=r, column=1, value=lab); a.font = BOLD if lab in ("Incremental net sales", "Channel contribution") else BLACK
    for col, f in zip((2, 3, 4), fs):
        c = m.cell(row=r, column=col, value=f); c.font = BLACK
        if fmt: c.number_format = fmt
    if tot == "SUM":
        c = m.cell(row=r, column=5, value=f"=SUM(B{r}:D{r})"); c.font = BLACK; c.number_format = fmt
    for col in range(1, 6): m.cell(row=r, column=col).border = Border(bottom=thin)
m["A24"] = "All formulas reference the Inputs sheet. Change Inputs!B21 to switch scenario."; m["A24"].font = Font(name=F, italic=True, size=9)

# ---------------- Scenario summary (all three side by side) ----------------
s = wb.create_sheet("Scenarios")
s.column_dimensions["A"].width = 46
for c in "BCD": s.column_dimensions[c].width = 16
s["A1"] = "All three scenarios, computed directly from Inputs"; s["A1"].font = Font(name=F, bold=True, size=13)
for i, h in enumerate(["", "Low", "Base", "High"], start=1):
    c = s.cell(row=3, column=i, value=h); c.font = HEAD; c.fill = HFILL
def r_(label): return NAMES[label]
summ = []
for idx, col in enumerate("BCD"):
    st1 = f"Inputs!{col}{r_('Stores carrying MAC, Year 1')}"
    st2 = f"{st1}*Inputs!{col}{r_('Store count multiplier, Year 2 (x Year 1)')}"
    st3 = f"{st1}*Inputs!{col}{r_('Store count multiplier, Year 3 (x Year 1)')}"
    upw = f"Inputs!{col}{r_('Lipstick units sold per store per week (steady state)')}"
    ramp = [f"Inputs!{col}{r_('Sell-through ramp, Year 1 (% of steady state)')}", f"Inputs!{col}{r_('Sell-through ramp, Year 2')}", f"Inputs!{col}{r_('Sell-through ramp, Year 3')}"]
    price = f"Inputs!{col}{r_('Shelf price per lipstick ($)')}"; rm = f"Inputs!{col}{r_('Retailer gross margin on health & beauty')}"
    gm = f"Inputs!{col}{r_('MAC gross margin on its own net sales')}"; ap = f"Inputs!{col}{r_('Advertising & promotion, % of channel sales')}"
    fx = f"Inputs!{col}{r_('Display fixture cost per new store ($, one-time)')}"; cn = f"Inputs!{col}{r_('Cannibalization (share of units that would have sold elsewhere)')}"
    ns = [f"({st}*{upw}*52*{rp}*{price}*(1-{rm}))" for st, rp in zip((st1, st2, st3), ramp)]
    newst = [st1, f"MAX({st2}-{st1},0)", f"MAX({st3}-{st2},0)"]
    contrib = [f"({n}*(1-{cn})*{gm}-{n}*{ap}-{ns_}*{fx})" for n, ns_ in zip(ns, newst)]
    vals = [f"={ns[0]}", f"={ns[1]}", f"={ns[2]}", f"={ns[1]}/{ns[0]}-1", f"={ns[2]}/{ns[1]}-1",
            f"={contrib[0]}", f"={contrib[1]}", f"={contrib[2]}", f"={contrib[0]}+{contrib[1]}+{contrib[2]}"]
    summ.append(vals)
labels = [("MAC net sales, Year 1", "$#,##0"), ("MAC net sales, Year 2", "$#,##0"), ("MAC net sales, Year 3", "$#,##0"),
          ("Growth, Year 2 vs Year 1", "0.0%"), ("Growth, Year 3 vs Year 2", "0.0%"),
          ("Channel contribution, Year 1", "$#,##0;($#,##0);-"), ("Channel contribution, Year 2", "$#,##0;($#,##0);-"),
          ("Channel contribution, Year 3", "$#,##0;($#,##0);-"), ("Channel contribution, 3-year total", "$#,##0;($#,##0);-")]
for i, (lab, fmt) in enumerate(labels):
    s.cell(row=4 + i, column=1, value=lab).font = BLACK
    for j in range(3):
        c = s.cell(row=4 + i, column=2 + j, value=summ[j][i]); c.font = BLACK; c.number_format = fmt

# ---------------- Benchmark (SQL output, values with source) ----------------
b = wb.create_sheet("Benchmark")
b["A1"] = "Company benchmark from SEC 10-K filings (output of sql/03_latest_benchmark.sql)"; b["A1"].font = Font(name=F, bold=True, size=13)
cols = ["ticker", "company", "latest_fy", "revenue_musd", "revenue_growth_pct", "revenue_cagr_3y_pct", "gross_margin_pct", "operating_margin_pct", "sga_pct", "advertising_pct"]
heads = ["Ticker", "Company", "Fiscal year ending", "Revenue ($M)", "Revenue growth %", "3-yr revenue CAGR %", "Gross margin %", "Operating margin %", "SG&A % of revenue", "Advertising % of revenue"]
bb = bench[bench.ticker != "CASY"]
for i, h in enumerate(heads, start=1):
    c = b.cell(row=3, column=i, value=h); c.font = HEAD; c.fill = HFILL; b.column_dimensions[c.column_letter].width = 16
b.column_dimensions["B"].width = 30
for r, (_, row) in enumerate(bb.iterrows(), start=4):
    for i, k in enumerate(cols, start=1):
        v = row[k]; v = None if pd.isna(v) else (v.item() if hasattr(v, "item") else v)
        c = b.cell(row=r, column=i, value=v); c.font = BLACK
        if i >= 4: c.number_format = "#,##0.0"
b.cell(row=r + 2, column=1, value="Source: SEC EDGAR XBRL company facts (data.sec.gov), annual 10-K values. Fiscal years differ: Estée Lauder and Coty end in June, e.l.f. in March, Ulta and Target in late January/early February.").font = Font(name=F, italic=True, size=9)

wb.save(ROOT / "outputs" / "MAC_Convenience_Entry_Model.xlsx")
print("saved")
