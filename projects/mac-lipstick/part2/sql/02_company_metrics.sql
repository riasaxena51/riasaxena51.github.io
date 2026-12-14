-- Revenue, gross profit, operating income and SG&A per company-year.
-- Companies tag revenue and cost of sales differently, so COALESCE across the tags each uses.
CREATE OR REPLACE VIEW company_year AS
WITH p AS (
    SELECT ticker, company, period_end, fiscal_year_end,
        MAX(CASE WHEN tag = 'RevenueFromContractWithCustomerExcludingAssessedTax' THEN val END) AS rev_asc606,
        MAX(CASE WHEN tag = 'Revenues' THEN val END)                AS rev_total,
        MAX(CASE WHEN tag = 'SalesRevenueNet' THEN val END)          AS rev_legacy,
        MAX(CASE WHEN tag = 'GrossProfit' THEN val END)              AS gross_profit_tagged,
        MAX(CASE WHEN tag IN ('CostOfGoodsAndServicesSold','CostOfRevenue','CostOfGoodsSold') THEN val END) AS cogs,
        MAX(CASE WHEN tag = 'OperatingIncomeLoss' THEN val END)      AS operating_income,
        MAX(CASE WHEN tag = 'SellingGeneralAndAdministrativeExpense' THEN val END) AS sga,
        MAX(CASE WHEN tag IN ('AdvertisingExpense','MarketingAndAdvertisingExpense') THEN val END) AS advertising
    FROM annual_facts
    GROUP BY ALL
)
SELECT ticker, company, period_end, fiscal_year_end,
       COALESCE(rev_total, rev_asc606, rev_legacy)                         AS revenue,
       COALESCE(gross_profit_tagged, COALESCE(rev_total, rev_asc606, rev_legacy) - cogs) AS gross_profit,
       operating_income, sga, advertising
FROM p;

-- Margins and growth, fiscal years ending 2021 onward.
CREATE OR REPLACE VIEW company_metrics AS
SELECT ticker, company, fiscal_year_end,
       ROUND(revenue / 1e6, 1)                                   AS revenue_musd,
       ROUND(100 * gross_profit / revenue, 1)                    AS gross_margin_pct,
       ROUND(100 * operating_income / revenue, 1)                AS operating_margin_pct,
       ROUND(100 * sga / revenue, 1)                             AS sga_pct,
       ROUND(100 * advertising / revenue, 1)                     AS advertising_pct,
       ROUND(100 * (revenue / LAG(revenue) OVER w - 1), 1)       AS revenue_growth_pct
FROM company_year
WINDOW w AS (PARTITION BY ticker ORDER BY period_end)
QUALIFY fiscal_year_end >= 2021
ORDER BY ticker, fiscal_year_end;
