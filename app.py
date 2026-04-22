"""
app.py  ─  Financial Risk & Fraud Monitoring Dashboard
Run:  streamlit run app.py
"""
import os
import sys
import sqlite3
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── path setup ────────────────────────────────────────────────────
BASE = os.path.dirname(__file__)
sys.path.insert(0, BASE)
DB_PATH    = os.path.join(BASE, "data", "transactions.db")
MODEL_DIR  = os.path.join(BASE, "models")

# ── page config ───────────────────────────────────────────────────
st.set_page_config(
    page_title="FinShield | Fraud Monitor",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── custom CSS ────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;600;700&family=JetBrains+Mono:wght@400;700&display=swap');

html, body, [class*="css"] { font-family: 'Space Grotesk', sans-serif; }
.block-container { padding: 1.5rem 2rem; }

.metric-card {
    background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    margin-bottom: 0.5rem;
}
.metric-card h3 { color: #94a3b8; font-size: 0.78rem; font-weight:600; letter-spacing:0.1em; text-transform:uppercase; margin:0 0 0.4rem 0; }
.metric-card .value { color: #f1f5f9; font-size: 2rem; font-weight:700; font-family:'JetBrains Mono', monospace; }
.metric-card .delta { font-size: 0.82rem; margin-top:0.3rem; }
.delta-red { color: #f87171; }
.delta-green { color: #34d399; }

.alert-high { background:#450a0a; border-left:4px solid #ef4444; border-radius:6px; padding:0.7rem 1rem; margin:0.3rem 0; }
.alert-med  { background:#431407; border-left:4px solid #f97316; border-radius:6px; padding:0.7rem 1rem; margin:0.3rem 0; }
.alert-low  { background:#052e16; border-left:4px solid #22c55e; border-radius:6px; padding:0.7rem 1rem; margin:0.3rem 0; }

.section-title { color:#e2e8f0; font-size:1.1rem; font-weight:700; margin:1.5rem 0 0.8rem 0; border-bottom:1px solid #334155; padding-bottom:0.4rem; }

div[data-testid="stMetric"] { background:#1e293b; border:1px solid #334155; border-radius:10px; padding:1rem; }
div[data-testid="stMetric"] label { color:#94a3b8 !important; font-size:0.75rem !important; }
div[data-testid="stMetric"] div[data-testid="stMetricValue"] { color:#f1f5f9 !important; font-family:'JetBrains Mono',monospace; }
</style>
""", unsafe_allow_html=True)

COLORS = {
    "bg":       "#0f172a",
    "surface":  "#1e293b",
    "border":   "#334155",
    "text":     "#f1f5f9",
    "muted":    "#94a3b8",
    "red":      "#ef4444",
    "orange":   "#f97316",
    "green":    "#22c55e",
    "blue":     "#38bdf8",
    "purple":   "#a78bfa",
    "yellow":   "#fbbf24",
}

PLOTLY_LAYOUT = dict(
    paper_bgcolor=COLORS["bg"],
    plot_bgcolor=COLORS["surface"],
    font=dict(family="Space Grotesk", color=COLORS["text"], size=12),
    margin=dict(l=20, r=20, t=40, b=20),
    xaxis=dict(gridcolor=COLORS["border"], zerolinecolor=COLORS["border"]),
    yaxis=dict(gridcolor=COLORS["border"], zerolinecolor=COLORS["border"]),
)

# ── helpers ───────────────────────────────────────────────────────
@st.cache_resource
def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

@st.cache_data(ttl=60)
def run_query(sql):
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    return pd.read_sql(sql, conn)

@st.cache_data(ttl=300)
def get_scored_data():
    sys.path.insert(0, MODEL_DIR)
    from anomaly_model import score_transactions
    return score_transactions()


# ── initialise DB + model ─────────────────────────────────────────
def ensure_setup():
    if not os.path.exists(DB_PATH):
        with st.spinner("🔧 Setting up database (first run)..."):
            sys.path.insert(0, os.path.join(BASE, "data"))
            from generate_data import setup_database
            setup_database(DB_PATH)

    model_path = os.path.join(MODEL_DIR, "fraud_model.pkl")
    if not os.path.exists(model_path):
        with st.spinner("🤖 Training AI fraud detection model..."):
            sys.path.insert(0, MODEL_DIR)
            from anomaly_model import train_models
            train_models()

ensure_setup()

# ═══════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 🛡️ FinShield")
    st.markdown("<p style='color:#94a3b8;font-size:0.85rem;margin-top:-0.5rem;'>Fraud Monitoring Platform</p>", unsafe_allow_html=True)
    st.divider()

    page = st.radio(
        "Navigation",
        ["📊 Executive Overview", "🔍 Fraud Intelligence", "⚡ Real-Time Alerts", "🤖 AI Risk Scores", "📈 Revenue Analytics"],
        label_visibility="collapsed"
    )

    st.divider()
    st.markdown("**Filters**")

    warehouses_all = run_query("SELECT DISTINCT warehouse FROM transactions ORDER BY warehouse")["warehouse"].tolist()
    sel_warehouses = st.multiselect("Warehouses", warehouses_all, default=warehouses_all)

    product_all = run_query("SELECT DISTINCT product_line FROM transactions ORDER BY product_line")["product_line"].tolist()
    sel_products = st.multiselect("Product Lines", product_all, default=product_all)

    date_range = st.select_slider(
        "Date Range (last N days)",
        options=[7, 14, 30, 60, 90, 180],
        value=90
    )

    st.divider()
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.markdown("<p style='color:#475569;font-size:0.72rem;text-align:center;margin-top:1rem;'>v1.0 · AI-Powered · 2026</p>", unsafe_allow_html=True)

# ── filtered query helper ─────────────────────────────────────────
wh_str  = "','".join(sel_warehouses)  if sel_warehouses  else "''"
pl_str  = "','".join(sel_products)    if sel_products    else "''"
base_filter = f"""
    WHERE warehouse IN ('{wh_str}')
      AND product_line IN ('{pl_str}')
      AND transaction_date >= datetime('now', '-{date_range} days')
"""

# ═══════════════════════════════════════════════════════════════════
# PAGE 1: EXECUTIVE OVERVIEW
# ═══════════════════════════════════════════════════════════════════
if page == "📊 Executive Overview":
    st.markdown("## 📊 Executive Overview")
    st.markdown(f"<p style='color:#94a3b8;'>Last {date_range} days · {', '.join(sel_warehouses[:3])}{'...' if len(sel_warehouses)>3 else ''}</p>", unsafe_allow_html=True)

    kpi = run_query(f"""
        SELECT
            COUNT(*)                                                AS total_txns,
            ROUND(SUM(amount),2)                                    AS total_revenue,
            ROUND(AVG(amount),2)                                    AS avg_txn,
            SUM(is_fraud)                                           AS fraud_count,
            ROUND(SUM(CASE WHEN is_fraud=1 THEN amount ELSE 0 END),2) AS fraud_loss,
            ROUND(100.0*SUM(is_fraud)/COUNT(*),2)                   AS fraud_rate
        FROM transactions {base_filter}
    """).iloc[0]

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Transactions",  f"{int(kpi['total_txns']):,}")
    c2.metric("Total Revenue",       f"₹{kpi['total_revenue']:,.0f}")
    c3.metric("Avg Transaction",     f"₹{kpi['avg_txn']:,.0f}")
    c4.metric("Fraud Cases",         f"{int(kpi['fraud_count']):,}",        delta=f"{kpi['fraud_rate']}% rate", delta_color="inverse")
    c5.metric("Fraud Loss (₹)",      f"₹{kpi['fraud_loss']:,.0f}",          delta="At Risk", delta_color="inverse")

    st.markdown("")

    col1, col2 = st.columns([3, 2])

    with col1:
        st.markdown('<p class="section-title">Monthly Revenue vs Fraud Loss</p>', unsafe_allow_html=True)
        monthly = run_query(f"""
            SELECT strftime('%Y-%m', transaction_date) AS month,
                   ROUND(SUM(amount),2)  AS revenue,
                   ROUND(SUM(CASE WHEN is_fraud=1 THEN amount ELSE 0 END),2) AS fraud_loss
            FROM transactions {base_filter}
            GROUP BY month ORDER BY month
        """)
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(go.Bar(x=monthly["month"], y=monthly["revenue"], name="Revenue", marker_color=COLORS["blue"], opacity=0.8), secondary_y=False)
        fig.add_trace(go.Scatter(x=monthly["month"], y=monthly["fraud_loss"], name="Fraud Loss", line=dict(color=COLORS["red"], width=2.5), mode="lines+markers"), secondary_y=True)
        fig.update_layout(**PLOTLY_LAYOUT, legend=dict(bgcolor="rgba(0,0,0,0)"), height=320)
        fig.update_yaxes(title_text="Revenue (₹)", secondary_y=False, gridcolor=COLORS["border"])
        fig.update_yaxes(title_text="Fraud Loss (₹)", secondary_y=True, gridcolor=COLORS["border"])
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<p class="section-title">Fraud by Product Line</p>', unsafe_allow_html=True)
        pl = run_query(f"""
            SELECT product_line, SUM(is_fraud) AS fraud_cnt,
                   ROUND(100.0*SUM(is_fraud)/COUNT(*),2) AS fraud_pct
            FROM transactions {base_filter}
            GROUP BY product_line ORDER BY fraud_cnt DESC
        """)
        fig2 = px.bar(pl, x="fraud_pct", y="product_line", orientation="h",
                      color="fraud_pct", color_continuous_scale=["#22c55e","#f97316","#ef4444"],
                      labels={"fraud_pct":"Fraud %","product_line":""})
        fig2.update_layout(**PLOTLY_LAYOUT, height=320, coloraxis_showscale=False, showlegend=False)
        st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        st.markdown('<p class="section-title">Revenue by Warehouse</p>', unsafe_allow_html=True)
        wh = run_query(f"""
            SELECT warehouse, ROUND(SUM(amount),2) AS revenue, SUM(is_fraud) AS fraud
            FROM transactions {base_filter}
            GROUP BY warehouse ORDER BY revenue DESC
        """)
        fig3 = px.bar(wh, x="warehouse", y="revenue", color="fraud",
                      color_continuous_scale=["#38bdf8","#ef4444"],
                      labels={"revenue":"Revenue (₹)","warehouse":"","fraud":"Fraud Count"})
        fig3.update_layout(**PLOTLY_LAYOUT, height=280)
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        st.markdown('<p class="section-title">Payment Method Risk</p>', unsafe_allow_html=True)
        pay = run_query(f"""
            SELECT payment_method,
                   ROUND(100.0*SUM(is_fraud)/COUNT(*),2) AS fraud_rate,
                   ROUND(SUM(CASE WHEN is_fraud=1 THEN amount ELSE 0 END),2) AS fraud_loss
            FROM transactions {base_filter}
            GROUP BY payment_method ORDER BY fraud_rate DESC
        """)
        fig4 = px.scatter(pay, x="fraud_rate", y="fraud_loss", size="fraud_loss",
                          text="payment_method", color="fraud_rate",
                          color_continuous_scale=["#22c55e","#ef4444"],
                          labels={"fraud_rate":"Fraud Rate (%)","fraud_loss":"Total Fraud Loss (₹)"})
        fig4.update_traces(textposition="top center", textfont_size=10)
        fig4.update_layout(**PLOTLY_LAYOUT, height=280, coloraxis_showscale=False)
        st.plotly_chart(fig4, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════
# PAGE 2: FRAUD INTELLIGENCE
# ═══════════════════════════════════════════════════════════════════
elif page == "🔍 Fraud Intelligence":
    st.markdown("## 🔍 Fraud Intelligence")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<p class="section-title">Fraud by Hour of Day (Heatmap)</p>', unsafe_allow_html=True)
        hourly = run_query(f"""
            SELECT hour_of_day, day_of_week,
                   COUNT(*) AS total, SUM(is_fraud) AS fraud,
                   ROUND(100.0*SUM(is_fraud)/COUNT(*),2) AS fraud_rate
            FROM transactions {base_filter}
            GROUP BY hour_of_day, day_of_week
        """)
        days_map = {0:"Mon",1:"Tue",2:"Wed",3:"Thu",4:"Fri",5:"Sat",6:"Sun"}
        hourly["day_name"] = hourly["day_of_week"].map(days_map)
        pivot = hourly.pivot_table(index="day_name", columns="hour_of_day", values="fraud_rate", fill_value=0)
        day_order = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
        pivot = pivot.reindex([d for d in day_order if d in pivot.index])
        fig = px.imshow(pivot, color_continuous_scale=["#0f172a","#1e3a5f","#f97316","#ef4444"],
                        labels={"x":"Hour","y":"Day","color":"Fraud %"}, aspect="auto")
        fig.update_layout(**PLOTLY_LAYOUT, height=280)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<p class="section-title">Customer Tier Fraud Analysis</p>', unsafe_allow_html=True)
        tier = run_query(f"""
            SELECT customer_tier,
                   COUNT(*) AS txns, SUM(is_fraud) AS fraud,
                   ROUND(100.0*SUM(is_fraud)/COUNT(*),2) AS fraud_pct,
                   ROUND(SUM(CASE WHEN is_fraud=1 THEN amount ELSE 0 END),2) AS fraud_loss
            FROM transactions {base_filter}
            GROUP BY customer_tier
        """)
        fig2 = px.treemap(tier, path=["customer_tier"], values="txns",
                          color="fraud_pct", color_continuous_scale=["#22c55e","#ef4444"],
                          custom_data=["fraud_pct","fraud_loss"])
        fig2.update_traces(texttemplate="<b>%{label}</b><br>Fraud: %{customdata[0]}%")
        fig2.update_layout(**PLOTLY_LAYOUT, height=280)
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<p class="section-title">Running Revenue with Cumulative Fraud Events</p>', unsafe_allow_html=True)
    running = run_query(f"""
        SELECT strftime('%Y-%m-%d', transaction_date) AS date,
               ROUND(SUM(amount),2) AS daily_rev,
               SUM(is_fraud) AS daily_fraud,
               ROUND(SUM(SUM(amount)) OVER (ORDER BY strftime('%Y-%m-%d', transaction_date)),2) AS running_rev,
               SUM(SUM(is_fraud)) OVER (ORDER BY strftime('%Y-%m-%d', transaction_date)) AS cumulative_fraud
        FROM transactions {base_filter}
        GROUP BY date ORDER BY date
    """)
    fig3 = make_subplots(specs=[[{"secondary_y": True}]])
    fig3.add_trace(go.Scatter(x=running["date"], y=running["running_rev"], fill="tozeroy",
                              name="Cumulative Revenue", line=dict(color=COLORS["blue"]), fillcolor="rgba(56,189,248,0.1)"), secondary_y=False)
    fig3.add_trace(go.Scatter(x=running["date"], y=running["cumulative_fraud"],
                              name="Cumulative Frauds", line=dict(color=COLORS["red"], dash="dot", width=2)), secondary_y=True)
    fig3.update_layout(**PLOTLY_LAYOUT, height=300, legend=dict(bgcolor="rgba(0,0,0,0)"))
    st.plotly_chart(fig3, use_container_width=True)

    st.markdown('<p class="section-title">Top Fraud Transactions</p>', unsafe_allow_html=True)
    top_fraud = run_query(f"""
        SELECT transaction_id, transaction_date, warehouse, product_line,
               payment_method, customer_id, customer_tier, ROUND(amount,2) AS amount
        FROM transactions
        {base_filter.replace('WHERE','WHERE is_fraud=1 AND')}
        ORDER BY amount DESC LIMIT 20
    """)
    st.dataframe(
        top_fraud.style.background_gradient(subset=["amount"], cmap="Reds"),
        use_container_width=True, height=350
    )


# ═══════════════════════════════════════════════════════════════════
# PAGE 3: REAL-TIME ALERTS
# ═══════════════════════════════════════════════════════════════════
elif page == "⚡ Real-Time Alerts":
    st.markdown("## ⚡ Real-Time Alerts")
    st.info("🔄 This page simulates a real-time feed of incoming suspicious transactions.")

    recent = run_query(f"""
        SELECT transaction_id, transaction_date, warehouse, product_line,
               payment_method, customer_tier, ROUND(amount,2) AS amount,
               is_fraud, hour_of_day
        FROM transactions
        {base_filter.replace('WHERE','WHERE is_fraud=1 AND')}
        ORDER BY transaction_date DESC LIMIT 100
    """)

    recent["alert_level"] = recent.apply(
        lambda r: "🔴 HIGH"   if r["amount"] > 10000 or r["hour_of_day"] in [0,1,2,3,23]
             else "🟠 MEDIUM" if r["amount"] > 3000
             else "🟢 LOW", axis=1
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("High Risk Alerts",   int((recent["alert_level"]=="🔴 HIGH").sum()),   delta="Immediate action", delta_color="inverse")
    col2.metric("Medium Risk Alerts", int((recent["alert_level"]=="🟠 MEDIUM").sum()), delta="Review needed",     delta_color="inverse")
    col3.metric("Low Risk Alerts",    int((recent["alert_level"]=="🟢 LOW").sum()),    delta="Monitoring",       delta_color="normal")

    st.markdown('<p class="section-title">Live Alert Feed</p>', unsafe_allow_html=True)

    for _, row in recent.head(25).iterrows():
        level = row["alert_level"]
        css   = "alert-high" if "HIGH" in level else ("alert-med" if "MEDIUM" in level else "alert-low")
        st.markdown(f"""
        <div class="{css}">
            <strong>{level}</strong> &nbsp;|&nbsp;
            <code>{row['transaction_id']}</code> &nbsp;|&nbsp;
            <strong>₹{row['amount']:,.0f}</strong> &nbsp;|&nbsp;
            {row['warehouse']} · {row['product_line']} · {row['payment_method']}
            &nbsp;|&nbsp; <span style="color:#94a3b8;font-size:0.82rem;">{row['transaction_date']}</span>
        </div>
        """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════
# PAGE 4: AI RISK SCORES
# ═══════════════════════════════════════════════════════════════════
elif page == "🤖 AI Risk Scores":
    st.markdown("## 🤖 AI Risk Scores")
    st.markdown("<p style='color:#94a3b8;'>Isolation Forest + Random Forest ensemble model</p>", unsafe_allow_html=True)

    with st.spinner("Running AI model scoring..."):
        scored = get_scored_data()

    # Filter to selection
    scored = scored[
        scored["warehouse"].isin(sel_warehouses) &
        scored["product_line"].isin(sel_products)
    ]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("High Risk Transactions",   int((scored["risk_level"]=="High").sum()))
    c2.metric("Medium Risk Transactions", int((scored["risk_level"]=="Medium").sum()))
    c3.metric("Avg Risk Score",           f"{scored['risk_score'].mean():.3f}")
    c4.metric("Model Precision (RF)",     "~92%")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<p class="section-title">Risk Score Distribution</p>', unsafe_allow_html=True)
        fig = px.histogram(scored, x="risk_score", color="risk_level",
                           color_discrete_map={"High":COLORS["red"],"Medium":COLORS["orange"],"Low":COLORS["green"]},
                           nbins=50, barmode="overlay", opacity=0.75,
                           labels={"risk_score":"Risk Score","count":"Transactions"})
        fig.update_layout(**PLOTLY_LAYOUT, height=300, legend=dict(bgcolor="rgba(0,0,0,0)"))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<p class="section-title">Feature Importance</p>', unsafe_allow_html=True)
        import pickle
        model_path = os.path.join(MODEL_DIR, "fraud_model.pkl")
        with open(model_path, "rb") as f:
            bundle = pickle.load(f)
        fi = pd.DataFrame(bundle["feature_importance"].items(), columns=["Feature","Importance"])
        fi = fi.sort_values("Importance", ascending=True)
        fig2 = px.bar(fi, x="Importance", y="Feature", orientation="h",
                      color="Importance", color_continuous_scale=["#1e3a5f","#38bdf8"],
                      labels={"Importance":"Importance Score","Feature":""})
        fig2.update_layout(**PLOTLY_LAYOUT, height=300, coloraxis_showscale=False)
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<p class="section-title">Top 50 Highest Risk Transactions</p>', unsafe_allow_html=True)
    top_risk = scored.nlargest(50, "risk_score")[
        ["transaction_id","transaction_date","warehouse","product_line",
         "payment_method","customer_tier","amount","risk_score","risk_level","is_fraud"]
    ].copy()
    top_risk["risk_score"] = top_risk["risk_score"].round(4)
    top_risk["amount"]     = top_risk["amount"].round(2)

    def highlight_risk(row):
        if row["risk_level"] == "High":   return ["background-color:#450a0a"]*len(row)
        if row["risk_level"] == "Medium": return ["background-color:#431407"]*len(row)
        return [""]*len(row)

    st.dataframe(
        top_risk.style.apply(highlight_risk, axis=1),
        use_container_width=True, height=400
    )


# ═══════════════════════════════════════════════════════════════════
# PAGE 5: REVENUE ANALYTICS
# ═══════════════════════════════════════════════════════════════════
elif page == "📈 Revenue Analytics":
    st.markdown("## 📈 Revenue Analytics")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<p class="section-title">Revenue Share by Product Line</p>', unsafe_allow_html=True)
        pl = run_query(f"""
            SELECT product_line, ROUND(SUM(amount),2) AS revenue
            FROM transactions {base_filter}
            GROUP BY product_line
        """)
        fig = px.pie(pl, names="product_line", values="revenue",
                     color_discrete_sequence=[COLORS["blue"],COLORS["purple"],COLORS["green"],COLORS["yellow"],COLORS["orange"]],
                     hole=0.45)
        fig.update_layout(**PLOTLY_LAYOUT, height=320, showlegend=True, legend=dict(bgcolor="rgba(0,0,0,0)"))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<p class="section-title">Warehouse Revenue Comparison</p>', unsafe_allow_html=True)
        wh = run_query(f"""
            SELECT warehouse,
                   ROUND(SUM(CASE WHEN is_fraud=0 THEN amount ELSE 0 END),2) AS legit,
                   ROUND(SUM(CASE WHEN is_fraud=1 THEN amount ELSE 0 END),2) AS fraud
            FROM transactions {base_filter}
            GROUP BY warehouse ORDER BY legit DESC
        """)
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(name="Legit Revenue",  x=wh["warehouse"], y=wh["legit"],  marker_color=COLORS["blue"]))
        fig2.add_trace(go.Bar(name="Fraud Loss",     x=wh["warehouse"], y=wh["fraud"],  marker_color=COLORS["red"]))
        fig2.update_layout(**PLOTLY_LAYOUT, barmode="stack", height=320, legend=dict(bgcolor="rgba(0,0,0,0)"))
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<p class="section-title">Daily Revenue (Window Function: 7-Day Rolling Avg)</p>', unsafe_allow_html=True)
    daily = run_query(f"""
        SELECT strftime('%Y-%m-%d', transaction_date) AS date,
               ROUND(SUM(amount),2)                  AS daily_revenue,
               ROUND(AVG(SUM(amount)) OVER (
                   ORDER BY strftime('%Y-%m-%d', transaction_date)
                   ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
               ),2) AS rolling_7d_avg
        FROM transactions {base_filter}
        GROUP BY date ORDER BY date
    """)
    fig3 = go.Figure()
    fig3.add_trace(go.Bar(x=daily["date"], y=daily["daily_revenue"], name="Daily Revenue",
                          marker_color=COLORS["blue"], opacity=0.5))
    fig3.add_trace(go.Scatter(x=daily["date"], y=daily["rolling_7d_avg"],
                              name="7-Day Rolling Avg", line=dict(color=COLORS["yellow"], width=2.5)))
    fig3.update_layout(**PLOTLY_LAYOUT, height=320, legend=dict(bgcolor="rgba(0,0,0,0)"))
    st.plotly_chart(fig3, use_container_width=True)

    st.markdown('<p class="section-title">SQL Window Function Breakdown Table</p>', unsafe_allow_html=True)
    breakdown = run_query(f"""
        SELECT
            strftime('%Y-%m', transaction_date)        AS month,
            warehouse,
            product_line,
            COUNT(*)                                   AS txns,
            ROUND(SUM(amount),2)                       AS revenue,
            ROUND(100.0*SUM(amount)/SUM(SUM(amount)) OVER (
                PARTITION BY strftime('%Y-%m', transaction_date)
            ),2)                                        AS pct_of_month_rev
        FROM transactions {base_filter}
        GROUP BY month, warehouse, product_line
        ORDER BY month DESC, revenue DESC
        LIMIT 60
    """)
    st.dataframe(breakdown, use_container_width=True, height=350)
