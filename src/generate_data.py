import os, random
import pandas as pd
from datetime import datetime, timedelta
from faker import Faker
from google import genai
from tqdm import tqdm

# paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "..", "data")
os.makedirs(DATA_DIR, exist_ok=True)

api_key = "api_key"
client = genai.Client(api_key=api_key)
fake = Faker()

def make_customers():
    customers = []
    start = datetime.now() - timedelta(days=180)
    
    for _ in range(500):
        d = fake.date_time_between(start_date=start, end_date="now")
        customers.append({
            "customer_id": fake.uuid4(),
            "name": fake.name(),
            "email": fake.company_email(),
            "industry": random.choice(["Fintech", "Healthcare", "E-commerce", "SaaS", "EdTech"]),
            "product_tier": random.choice(["Basic", "Pro", "Enterprise"]),
            "acquisition_date": d.strftime("%Y-%m-%d %H:%M:%S"),
            "engagement_score": random.randint(1, 100)
        })
    
    pd.DataFrame(customers).to_csv(os.path.join(DATA_DIR, "customers.csv"), index=False)
    return customers

def get_ticket_text(cat):
    prompt = f"Write a short support ticket for: {cat}. Format: SUBJECT: [sub] DESCRIPTION: [desc]"
    try:
        res = client.models.generate_content(model='gemini-1.5-flash', contents=prompt).text.strip()
        sub = res.split("SUBJECT:")[1].split("DESCRIPTION:")[0].strip()
        desc = res.split("DESCRIPTION:")[1].strip()
        return sub, desc
    except:
        return f"Issue with {cat}", "Need help with this."

def make_tickets(customers):
    tickets = []
    cats = ["Billing", "Technical Issue", "Feature Request", "Account Access"]
    
    # get some pre-generated texts to save api calls
    pool = {c: [get_ticket_text(c) for _ in range(5)] for c in cats}

    for _ in tqdm(range(1000)):
        c = random.choice(customers)
        c_date = datetime.strptime(c["acquisition_date"], "%Y-%m-%d %H:%M:%S")
        t_date = fake.date_time_between(start_date=c_date, end_date="now")
        cat = random.choice(cats)
        stat = random.choice(["Resolved", "Closed", "Open", "Escalated"])
        
        sub, desc = random.choice(pool[cat])

        tickets.append({
            "ticket_id": fake.uuid4(),
            "customer_id": c["customer_id"],
            "category": cat,
            "subject": sub,
            "description": desc,
            "status": stat,
            "creation_date": t_date.strftime("%Y-%m-%d %H:%M:%S"),
            "resolution_hours": random.randint(1, 72) if stat in ["Resolved", "Closed"] else None
        })

    pd.DataFrame(tickets).to_csv(os.path.join(DATA_DIR, "tickets.csv"), index=False)

if __name__ == "__main__":
    custs = make_customers()
    make_tickets(custs)
    print("done generating data")