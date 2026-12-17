-- One row per bank per quarter. Every metric is a percentage.
CREATE VIEW metrics AS
WITH combined AS (
    -- Add merged charters to the bank that absorbed them, as if always one bank.
    -- Dollar amounts can be added. Ratios cannot, so capital uses the surviving charter only.
    SELECT GROUP_CERT,
           BANK,
           REPDTE,
           SUM(LNLSGR)  AS total_loans,
           SUM(LNCRCD)  AS card_loans,
           SUM(NTCRCDQ) AS charge_offs_qtr,
           SUM(P3CRCD)  AS past_due_30_89,
           SUM(P9CRCD)  AS past_due_90,
           SUM(NACRCD)  AS nonaccrual,
           MAX(CASE WHEN CERT = GROUP_CERT THEN RBCT1CER END) AS cet1,
           MAX(CASE WHEN CERT = GROUP_CERT THEN RBCRWAJ  END) AS total_capital,
           MAX(CASE WHEN CERT = GROUP_CERT THEN RBC1AAJ  END) AS leverage
    FROM raw_financials
    GROUP BY GROUP_CERT, BANK, REPDTE
),
base AS (
    SELECT *,
           LAG(card_loans) OVER (PARTITION BY GROUP_CERT ORDER BY REPDTE) AS prev_card_loans
    FROM combined
)
SELECT GROUP_CERT AS cert,
       BANK       AS bank,
       REPDTE     AS quarter,
       card_loans,
       -- Card loans only -------------------------------------------------------
       -- Annualised quarterly net charge-offs over average card loans.
       -- The FDIC's own NTCRCDQR is not used: it divides by total assets.
       -- CASE: a portfolio held for sale reports zero charge-offs (see docs/exceptions.csv),
       -- and a new portfolio under $1bn gives unstable rates. Neither is a real loss rate.
       CASE WHEN card_loans < 1000000 OR prev_card_loans < 1000000 OR charge_offs_qtr = 0 THEN NULL
            ELSE ROUND(100.0 * charge_offs_qtr * 4 / ((card_loans + prev_card_loans) / 2.0), 4)
       END AS nco_rate,
       CASE WHEN card_loans < 1000000 THEN NULL
            ELSE ROUND(100.0 * past_due_30_89 / card_loans, 4) END AS early_delinquency,
       -- 90+ days and nonaccrual are added because banks split them differently.
       CASE WHEN card_loans < 1000000 THEN NULL
            ELSE ROUND(100.0 * (past_due_90 + nonaccrual) / card_loans, 4) END AS serious_delinquency,
       -- Whole bank ------------------------------------------------------------
       ROUND(cet1, 4)          AS cet1,
       ROUND(total_capital, 4) AS total_capital,
       ROUND(leverage, 4)      AS leverage,
       -- Context only: describes the business model, so it has no limit.
       ROUND(100.0 * card_loans / total_loans, 4) AS card_concentration
FROM base
WHERE prev_card_loans IS NOT NULL;

-- Pooled line for comparison. Goldman Sachs is left out of every quarter, because its
-- book was held for sale from December 2025 and the group must not change over time.
DROP VIEW IF EXISTS nine_bank_total;
CREATE VIEW nine_bank_total AS
WITH pooled AS (
    SELECT REPDTE,
           SUM(LNCRCD) AS card_loans, SUM(NTCRCDQ) AS charge_offs_qtr,
           SUM(P3CRCD) AS past_due_30_89, SUM(P9CRCD) + SUM(NACRCD) AS serious
    FROM raw_financials
    WHERE GROUP_CERT <> 33124
    GROUP BY REPDTE
),
lagged AS (
    SELECT *, LAG(card_loans) OVER (ORDER BY REPDTE) AS prev_card_loans FROM pooled
)
SELECT REPDTE AS quarter,
       ROUND(100.0 * charge_offs_qtr * 4 / ((card_loans + prev_card_loans) / 2.0), 4) AS nco_rate,
       ROUND(100.0 * past_due_30_89 / card_loans, 4) AS early_delinquency,
       ROUND(100.0 * serious / card_loans, 4)        AS serious_delinquency
FROM lagged
WHERE prev_card_loans IS NOT NULL;
