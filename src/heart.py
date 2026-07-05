import os, sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "..", "data", "crm.db")

def print_heart():
    conn = sqlite3.connect(DB_PATH)
    c = pd.read_sql_query("SELECT * FROM customers", conn)
    t = pd.read_sql_query("SELECT * FROM tickets", conn)

    csat = (c['engagement_score'].mean() / 100) * 5
    eng = len(t) / len(c)
    adop = (len(c[c['product_tier'].isin(['Pro', 'Enterprise'])]) / len(c)) * 100
    
    tc = t.groupby('customer_id').size().reset_index(name='c')
    merged = c.merge(tc, on='customer_id', how='left').fillna(0)
    ret = 100 - (100 - merged['engagement_score'] + (merged['c'] * 5)).clip(0, 100).mean()
    
    res = (len(t[t['status'].isin(['Resolved', 'Closed'])]) / len(t)) * 100

    print("HEART Metrics:")
    print(f"Happiness: {csat:.1f}/5")
    print(f"Engagement: {eng:.1f}")
    print(f"Adoption: {adop:.1f}%")
    print(f"Retention: {ret:.1f}%")
    print(f"Task Success: {res:.1f}%")

if __name__ == "__main__":
    print_heart()
