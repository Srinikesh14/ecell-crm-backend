import os
from typing import TypedDict, Literal
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langgraph.graph import StateGraph, END

os.environ["GOOGLE_API_KEY"] = "YOUR_API_KEY_HERE"
llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0.2)

def summarize_ticket(desc):
    prompt = PromptTemplate.from_template(
        "Analyze ticket: {ticket}\nFormat:\n- Key Issues: [sum]\n- Urgency: [Low/Medium/High]\n- Resolution Path: [steps]"
    )
    chain = prompt | llm | StrOutputParser() 
    return chain.invoke({"ticket": desc})

class TicketState(TypedDict):
    ticket_id: str
    description: str
    priority: str
    assigned_agent: str

def analyze_priority(state: TicketState):
    prompt = f"Read this: {state['description']}. Is urgency High, Medium, or Low? Reply 1 word: High, Medium, or Low."
    chain = llm | StrOutputParser()
    res = chain.invoke(prompt).strip()
    
    priority = res if res in ["High", "Medium", "Low"] else "Medium" 
    return {"priority": priority}

def escalate_node(state: TicketState):
    return {"assigned_agent": "Human Support"}

def bot_node(state: TicketState):
    return {"assigned_agent": "AI Bot"}

def route(state: TicketState) -> Literal["escalate", "bot"]:
    if state["priority"] == "High":
        return "escalate"
    return "bot"

# setup graph
workflow = StateGraph(TicketState)
workflow.add_node("analyze", analyze_priority)
workflow.add_node("escalate", escalate_node)
workflow.add_node("bot", bot_node)

workflow.set_entry_point("analyze")
workflow.add_conditional_edges("analyze", route)
workflow.add_edge("escalate", END)
workflow.add_edge("bot", END)

ticket_router_app = workflow.compile()
