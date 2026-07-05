import os, sys, json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(BASE_DIR, "..", "src"))

from crm import CRMDatabase
from agents import ticket_router_app

app = FastAPI()
db = CRMDatabase()
db.load_csv_data()

class TicketReq(BaseModel):
    ticket_id: str
    description: str

@app.get("/")
def index():
    return {"status": "running"}

@app.get("/customers/{cid}")
def get_cust(cid: str):
    c = db.get_customer(cid)
    if not c:
        raise HTTPException(404, "customer not found")
    
    return {
        "profile": c,
        "timeline": db.get_timeline(cid)
    }

@app.post("/tickets/route")
def route_ticket(req: TicketReq):
    state = {
        "ticket_id": req.ticket_id,
        "description": req.description,
        "priority": "",
        "assigned_agent": ""
    }
    
    res = ticket_router_app.invoke(state)
    return {"routing_result": res}

@app.get("/analytics/cohorts")
def get_cohorts():
    path = os.path.join(BASE_DIR, "..", "data", "cohort_analysis.json")
    try:
        with open(path, "r") as f:
            return json.load(f)
    except:
        return {"error": "no data found"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)