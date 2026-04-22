"""
generate_data.py
Generates synthetic transaction data and stores it in SQLite.
"""
import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
random.seed(42)
np.random.seed(42)

WAREHOUSES = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Hyderabad"]
PRODUCT_LINES = ["Electronics", "Apparel", "Groceries", "Pharma", "Automotive"]
PAYMENT_METHODS = ["Credit Card", "UPI", "Net Banking", "Debit Card", "Cash"]
CUSTOMER_TIERS = ["Gold", "Silver", "Bronze", "Platinum"]

def generate_transactions(n=5000):
    records = []
    start_date = datetime.now() - timedelta(days=180)

    for i in range(n):
        is_fraud = np.random.choice([0, 1], p=[0.94, 0.06])
        txn_date = start_date + timedelta(
            days=random.randint(0, 180),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59)
        )
        warehouse = random.choice(WAREHOUSES)
        product_line = random.choice(PRODUCT_LINES)
        payment = random.choice(PAYMENT_METHODS)
        customer_tier = random.choice(CUSTOMER_TIERS)

        if is_fraud:
            amount = round(np.random.uniform(5000, 50000), 2)
            quantity = random.randint(10, 100)
            hour = random.choice([1, 2, 3, 23, 0])  # odd hours
        else:
            amount = round(np.random.exponential(1500) + 200, 2)
            quantity = random.randint(1, 20)
            hour = txn_date.hour

        records.append({
            "transaction_id": f"TXN{100000 + i}",
            "transaction_date": txn_date.strftime("%Y-%m-%d %H:%M:%S"),
            "warehouse": warehouse,
            "product_line": product_line,
            "payment_method": payment,
            "customer_tier": customer_tier,
            "amount": amount,
            "quantity": quantity,
            "hour_of_day": hour,
            "day_of_week": txn_date.weekday(),
            "is_fraud": is_fraud,
            "customer_id": f"CUST{random.randint(1000, 9999)}",
        })

    return pd.DataFrame(records)


def setup_database(db_path="transactions.db"):
    df = generate_transactions(5000)
    conn = sqlite3.connect(db_path)
    df.to_sql("transactions", conn, if_exists="replace", index=False)

    # Create indexes for faster SQL queries
    conn.execute("CREATE INDEX IF NOT EXISTS idx_date ON transactions(transaction_date)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_warehouse ON transactions(warehouse)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_fraud ON transactions(is_fraud)")
    conn.commit()
    conn.close()
    print(f"Database created at {db_path} with {len(df)} records.")
    print(f"Fraud transactions: {df['is_fraud'].sum()} ({df['is_fraud'].mean()*100:.1f}%)")
    return db_path


if __name__ == "__main__":
    setup_database()
