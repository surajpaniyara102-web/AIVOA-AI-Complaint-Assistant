# 1. Standard Library Imports
import json
import os
from typing import TypedDict

# 2. Third-Party Imports
from dotenv import load_dotenv
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from groq import Groq
from langgraph.graph import StateGraph, END
from pydantic import BaseModel
from sqlalchemy.orm import Session

# 3. Local Imports
from database import SessionLocal, ComplaintDB

# 4. Load Environment Variables
load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

groq_client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
class AgentState(TypedDict):
    text: str
    result: dict

def extract_information(state: AgentState):
    prompt = f"""
    You are an expert AI for a pharmaceutical Quality Management System.
    Read the customer complaint and extract the details. Also, generate a logical Root Cause and CAPA (Corrective and Preventive Action).
    If a detail is not mentioned in the text, return an empty string "".

    Fields to extract:
    - complaint_source
    - customer_name
    - product_name
    - product_strength
    - batch_number
    - manufacturing_date
    - expiry_date
    - quantity_affected
    - complaint_type
    - complaint_date
    - severity
    - priority
    - root_cause (Write a brief 1-sentence possible root cause based on the complaint type)
    - capa_recommendation (Write a brief 1-sentence recommended action to prevent this in the future)

    Complaint Text: "{state['text']}"
    
    Reply ONLY in valid JSON format matching the keys exactly.
    """
    
    response = groq_client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model="llama-3.3-70b-versatile",
        response_format={"type": "json_object"}
    )
    
    extracted = json.loads(response.choices[0].message.content)
    extracted["original_text"] = state["text"]
    return {"result": extracted}

graph = StateGraph(AgentState)
graph.add_node("extract_node", extract_information)
graph.set_entry_point("extract_node")
graph.add_edge("extract_node", END)
ai_workflow = graph.compile()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class ComplaintInput(BaseModel):
    text: str

@app.post("/api/submit-complaint")
def process_complaint(complaint: ComplaintInput, db: Session = Depends(get_db)):
    initial_state = {"text": complaint.text, "result": {}}
    final_state = ai_workflow.invoke(initial_state)
    ai_data = final_state["result"]
    
    new_complaint = ComplaintDB(
        customer_name=ai_data.get("customer_name", ""),
        complaint_source=ai_data.get("complaint_source", ""),
        product_name=ai_data.get("product_name", ""),
        product_strength=ai_data.get("product_strength", ""),
        batch_number=ai_data.get("batch_number", ""),
        manufacturing_date=ai_data.get("manufacturing_date", ""),
        expiry_date=ai_data.get("expiry_date", ""),
        quantity_affected=ai_data.get("quantity_affected", ""),
        complaint_type=ai_data.get("complaint_type", ""),
        complaint_date=ai_data.get("complaint_date", ""),
        severity=ai_data.get("severity", ""),
        priority=ai_data.get("priority", ""),
        root_cause=ai_data.get("root_cause", ""),
        capa_recommendation=ai_data.get("capa_recommendation", ""),
        original_text=ai_data.get("original_text", complaint.text)
    )
    db.add(new_complaint)
    db.commit()
    
    return {"status": "success", "extracted_data": ai_data}