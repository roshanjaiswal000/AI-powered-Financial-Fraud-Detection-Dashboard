"""
sql_queries.py
All SQL queries for the fraud dashboard using window functions,
date truncation, conditional aggregation, and joins.
"""

# ── 1. KPI SUMMARY ──────────────────────────────────────────────
KPI_SUMMARY = """
SELECT
    COUNT(*)                                         AS total_transactions,
    ROUND(SUM(amount), 2)                            AS total_revenue,
    ROUND(AVG(amount), 2)                            AS avg_transaction_value,
    SUM(is_fraud)                                    AS fraud_count,
    ROUND(SUM(CASE WHEN is_fraud=1 THEN amount ELSE 0 END), 2) AS fraud_revenue_loss,
    ROUND(100.0 * SUM(is_fraud) / COUNT(*), 2)       AS fraud_rate_pct
FROM transactions;
"""

# ── 2. REVENUE BY WAREHOUSE (with fraud breakdown) ───────────────
REVENUE_BY_WAREHOUSE = """
SELECT
    warehouse,
    COUNT(*)                                                    AS txn_count,
    ROUND(SUM(amount), 2)                                       AS total_revenue,
    ROUND(SUM(CASE WHEN is_fraud=0 THEN amount ELSE 0 END), 2)  AS legit_revenue,
    ROUND(SUM(CASE WHEN is_fraud=1 THEN amount ELSE 0 END), 2)  AS fraud_loss,
    SUM(is_fraud)                                               AS fraud_txns,
    ROUND(100.0 * SUM(is_fraud) / COUNT(*), 2)                  AS fraud_pct
FROM transactions
GROUP BY warehouse
ORDER BY total_revenue DESC;
"""

# ── 3. MONTHLY REVENUE TREND (date truncation) ───────────────────
MONTHLY_TREND = """
SELECT
    strftime('%Y-%m', transaction_date)    AS month,
    COUNT(*)                               AS txn_count,
    ROUND(SUM(amount), 2)                  AS revenue,
    SUM(is_fraud)                          AS fraud_count,
    ROUND(SUM(CASE WHEN is_fraud=1 THEN amount ELSE 0 END), 2) AS fraud_loss
FROM transactions
GROUP BY strftime('%Y-%m', transaction_date)
ORDER BY month;
"""

# ── 4. PRODUCT LINE PERFORMANCE ──────────────────────────────────
PRODUCT_LINE_STATS = """
SELECT
    product_line,
    COUNT(*)                            AS txn_count,
    ROUND(SUM(amount), 2)               AS total_revenue,
    ROUND(AVG(amount), 2)               AS avg_amount,
    SUM(is_fraud)                       AS fraud_count,
    ROUND(100.0*SUM(is_fraud)/COUNT(*), 2) AS fraud_pct
FROM transactions
GROUP BY product_line
ORDER BY total_revenue DESC;
"""

# ── 5. PAYMENT METHOD FRAUD ANALYSIS ─────────────────────────────
PAYMENT_FRAUD = """
SELECT
    payment_method,
    COUNT(*)                               AS total_txns,
    SUM(is_fraud)                          AS fraud_txns,
    ROUND(100.0*SUM(is_fraud)/COUNT(*), 2) AS fraud_rate,
    ROUND(SUM(CASE WHEN is_fraud=1 THEN amount ELSE 0 END), 2) AS fraud_amount
FROM transactions
GROUP BY payment_method
ORDER BY fraud_rate DESC;
"""

# ── 6. HOURLY FRAUD HEATMAP ──────────────────────────────────────
HOURLY_FRAUD = """
SELECT
    hour_of_day,
    COUNT(*)                               AS total_txns,
    SUM(is_fraud)                          AS fraud_txns,
    ROUND(100.0*SUM(is_fraud)/COUNT(*), 2) AS fraud_rate
FROM transactions
GROUP BY hour_of_day
ORDER BY hour_of_day;
"""

# ── 7. WINDOW FUNCTION: Running revenue + fraud rank ─────────────
RUNNING_REVENUE = """
SELECT
    strftime('%Y-%m-%d', transaction_date) AS date,
    ROUND(SUM(amount), 2)                  AS daily_revenue,
    SUM(is_fraud)                          AS daily_fraud,
    ROUND(SUM(SUM(amount)) OVER (
        ORDER BY strftime('%Y-%m-%d', transaction_date)
    ), 2)                                  AS running_revenue
FROM transactions
GROUP BY strftime('%Y-%m-%d', transaction_date)
ORDER BY date;
"""

# ── 8. TOP SUSPICIOUS TRANSACTIONS ───────────────────────────────
TOP_SUSPICIOUS = """
SELECT
    transaction_id,
    transaction_date,
    warehouse,
    product_line,
    payment_method,
    customer_id,
    customer_tier,
    ROUND(amount, 2) AS amount,
    is_fraud
FROM transactions
WHERE is_fraud = 1
ORDER BY amount DESC
LIMIT 50;
"""

# ── 9. CUSTOMER TIER ANALYSIS ────────────────────────────────────
CUSTOMER_TIER_STATS = """
SELECT
    customer_tier,
    COUNT(*)                               AS txn_count,
    ROUND(SUM(amount), 2)                  AS total_spend,
    ROUND(AVG(amount), 2)                  AS avg_spend,
    SUM(is_fraud)                          AS fraud_count,
    ROUND(100.0*SUM(is_fraud)/COUNT(*), 2) AS fraud_pct
FROM transactions
GROUP BY customer_tier
ORDER BY total_spend DESC;
"""
