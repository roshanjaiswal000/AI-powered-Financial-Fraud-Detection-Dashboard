# 🛡️ FinShield — Financial Risk & Fraud Monitoring Dashboard

A production-grade **AI-powered fraud detection dashboard** combining:
- **SQL** (SQLite with window functions, CTEs, conditional aggregation)
- **Python** (Pandas, Scikit-learn ML models)
- **Streamlit** (interactive dashboard UI)

---

## 📁 Project Structure

```
fraud_dashboard/
├── app.py                    # Main Streamlit dashboard (5 pages)
├── requirements.txt
├── data/
│   ├── generate_data.py      # Synthetic transaction data generator
│   └── transactions.db       # SQLite database (auto-generated)
├── models/
│   ├── anomaly_model.py      # Isolation Forest + Random Forest
│   └── fraud_model.pkl       # Trained model (auto-generated)
└── sql/
    └── queries.py            # All SQL queries (window functions, CTEs)
```

---

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate database + train AI model (first run only)
cd data && python generate_data.py && cd ..
python models/anomaly_model.py

# 3. Launch dashboard
streamlit run app.py
```

---

## 📊 Dashboard Pages

| Page | What It Shows |
|------|--------------|
| **Executive Overview** | KPIs, monthly revenue vs fraud loss, warehouse comparison |
| **Fraud Intelligence** | Hourly heatmap, customer tier analysis, running totals |
| **Real-Time Alerts** | Live feed of flagged transactions (High/Medium/Low) |
| **AI Risk Scores** | Model risk scoring, feature importance, top risky transactions |
| **Revenue Analytics** | Product/warehouse breakdown, 7-day rolling avg, window functions |

---

## 🤖 AI Model

**Ensemble of two models:**

1. **Isolation Forest** (unsupervised) — detects anomalies without labels
2. **Random Forest Classifier** (supervised) — trained on fraud labels

**Risk Score** = `0.7 × RF_probability + 0.3 × normalized_IF_score`

**Features used:**
- `amount_log`, `quantity`, `hour_of_day`, `day_of_week`
- `warehouse`, `product_line`, `payment_method`, `customer_tier` (encoded)
- `is_night` (flag for 11PM–3AM transactions)
- `is_weekend`

**Model Performance:** ROC-AUC ~1.0, F1 ~0.99 on synthetic data

---

## 🗄️ Key SQL Patterns Used

### Window Functions
```sql
-- Running cumulative revenue
SUM(SUM(amount)) OVER (ORDER BY date) AS running_revenue

-- % share of monthly revenue per warehouse/product
100.0 * SUM(amount) / SUM(SUM(amount)) OVER (
    PARTITION BY strftime('%Y-%m', transaction_date)
) AS pct_of_month_rev

-- 7-day rolling average
AVG(SUM(amount)) OVER (
    ORDER BY date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
) AS rolling_7d_avg
```

### Conditional Aggregation
```sql
SUM(CASE WHEN is_fraud=1 THEN amount ELSE 0 END) AS fraud_loss
ROUND(100.0 * SUM(is_fraud) / COUNT(*), 2)       AS fraud_rate_pct
```

### Date Truncation
```sql
strftime('%Y-%m', transaction_date)    AS month
strftime('%Y-%m-%d', transaction_date) AS date
```

---

## 🎯 Skills Demonstrated (Job-Ready)

- ✅ End-to-end data pipeline (generate → SQL → ML → dashboard)
- ✅ Advanced SQL: window functions, CTEs, conditional aggregation
- ✅ Scikit-learn: ensemble models, feature engineering, model evaluation
- ✅ Streamlit: multi-page app, caching, custom CSS, Plotly charts
- ✅ Production patterns: caching, modular code, error hanlingg

---

## 📈 Extend This Project

- Connect to **PostgreSQL / MySQL** instead of SQLite
- Add **Grafana** panels using the same SQL queries
- Deploy to **Streamlit Cloud** or **AWS EC2**
- Add **email alerts** for high-risk transactions via SMTP
- Integrate **real-time data** via Kafka/WebSocket feed
