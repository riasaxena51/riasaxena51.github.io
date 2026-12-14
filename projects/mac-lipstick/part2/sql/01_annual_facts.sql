-- One value per company, line item and fiscal year, taken from 10-K filings.
-- XBRL repeats each number in later filings, so keep the most recently filed version
-- so restatements win.
CREATE OR REPLACE VIEW annual_facts AS
WITH annual AS (
    SELECT ticker, company, tag, "end" AS period_end, val, filed,
           EXTRACT(year FROM "end") AS fiscal_year_end
    FROM sec_facts
    WHERE form = '10-K'
      AND unit = 'USD'
      AND start IS NOT NULL
      AND datediff('day', start, "end") BETWEEN 350 AND 380   -- full fiscal years only
),
ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY ticker, tag, period_end ORDER BY filed DESC) AS rn
    FROM annual
)
SELECT ticker, company, tag, period_end, fiscal_year_end, val
FROM ranked
WHERE rn = 1;
