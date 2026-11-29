SELECT
    segment,
    COUNT(*) AS n_customers,
    COUNT(*) FILTER (WHERE visit = 1) AS n_visitors,
    COUNT(*) FILTER (WHERE conversion = 1) AS n_buyers,
    SUM(spend) AS total_spend,
    SUM(spend * spend) AS sum_spend_sq,
    COUNT(*) FILTER (
        WHERE visit IS NULL OR visit NOT IN (0, 1)
           OR conversion IS NULL OR conversion NOT IN (0, 1)
           OR spend IS NULL
    ) AS invalid_outcome_rows
FROM read_csv(?, header = true, types = {'spend': 'DECIMAL(18,2)'})
WHERE segment IN ('No E-Mail', 'Mens E-Mail', 'Womens E-Mail')
GROUP BY segment;
