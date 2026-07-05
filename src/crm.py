import os, sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "..", "data")
DB_PATH = os.path.join(DATA_DIR, "crm.db")

class CRMDatabase:
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row 
        self.cursor = self.conn.cursor()

    def load_csv_data(self):
        self.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='customers'")
        if self.cursor.fetchone():
            return

        try:
            c_df = pd.read_csv(os.path.join(DATA_DIR, "customers.csv"))
            t_df = pd.read_csv(os.path.join(DATA_DIR, "tickets.csv"))
            
            c_df.to_sql('customers', self.conn, if_exists='replace', index=False)
            t_df.to_sql('tickets', self.conn, if_exists='replace', index=False)
            print("loaded data")
        except:
            print("error loading csv files")

    def get_customer(self, cid):
        self.cursor.execute("SELECT * FROM customers WHERE customer_id = ?", (cid,))
        row = self.cursor.fetchone()
        return dict(row) if row else None

    def get_tickets(self, cid):
        self.cursor.execute("SELECT * FROM tickets WHERE customer_id = ? ORDER BY creation_date DESC", (cid,))
        return [dict(row) for row in self.cursor.fetchall()]

    def update_ticket(self, tid, status):
        if status not in ["Open", "In Progress", "Escalated", "Resolved", "Closed"]:
            return False
            
        self.cursor.execute("UPDATE tickets SET status = ? WHERE ticket_id = ?", (status, tid))
        self.conn.commit()
        return True

    def get_timeline(self, cid):
        c = self.get_customer(cid)
        if not c: 
            return "not found"

        tickets = self.get_tickets(cid)
        timeline = [f"[{c['acquisition_date']}] - Joined (Tier: {c['product_tier']})"]
        
        for t in tickets:
            timeline.append(f"[{t['creation_date']}] - Ticket: {t['category']} ({t['status']})")
        
        timeline.sort()
        return timeline