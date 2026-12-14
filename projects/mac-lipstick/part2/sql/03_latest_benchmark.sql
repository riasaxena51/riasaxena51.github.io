-- Latest fiscal year per company plus 3-year revenue CAGR: the benchmark table on the case study.
WITH latest AS (
    SELECT ticker, MAX(fiscal_year_end) AS fy FROM company_metrics WHERE revenue_musd IS NOT NULL GROUP BY ticker
),
base AS (
    SELECT m.ticker, m.revenue_musd AS rev_3y_ago
    FROM company_metrics m JOIN latest l ON m.ticker = l.ticker AND m.fiscal_year_end = l.fy - 3
)
SELECT m.ticker, m.company, m.fiscal_year_end AS latest_fy, m.revenue_musd,
       m.revenue_growth_pct, m.gross_margin_pct, m.operating_margin_pct, m.sga_pct, m.advertising_pct,
       ROUND(100 * (POWER(m.revenue_musd / b.rev_3y_ago, 1.0 / 3) - 1), 1) AS revenue_cagr_3y_pct
FROM company_metrics m
JOIN latest l ON m.ticker = l.ticker AND m.fiscal_year_end = l.fy
LEFT JOIN base b ON b.ticker = m.ticker
ORDER BY m.revenue_musd DESC;
