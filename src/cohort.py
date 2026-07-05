import os, sqlite3, json
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "..", "data", "crm.db")

def run_cohorts():
    conn = sqlite3.connect(DB_PATH)
    c_df = pd.read_sql_query("SELECT * FROM customers", conn)
    t_df = pd.read_sql_query("SELECT * FROM tickets", conn)

    c_df['acquisition_date'] = pd.to_datetime(c_df['acquisition_date'])
    c_df['cohort'] = c_df['acquisition_date'].dt.to_period('M').astype(str)

    tc = t_df.groupby('customer_id').size().reset_index(name='count')
    c_df = c_df.merge(tc, on='customer_id', how='left').fillna(0)

    # churn formula
    c_df['churn_prob'] = c_df.apply(
        lambda r: min(100, max(0, 100 - r['engagement_score'] + (r['count'] * 5))), axis=1
    )

    metrics = c_df.groupby('cohort').agg(
        total=('customer_id', 'count'),
        avg_eng=('engagement_score', 'mean'),
        avg_churn=('churn_prob', 'mean')
    ).reset_index()

    out_path = os.path.join(BASE_DIR, "..", "data", "cohort_analysis.json")
    with open(out_path, "w") as f:
        json.dump(metrics.to_dict(orient='records'), f, indent=4)

    print("saved cohort data")
    print(metrics)

if __name__ == "__main__":
    run_cohorts()