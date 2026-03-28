import os
import operator
from typing import Annotated, List, TypedDict
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

# ==========================================
# 0. SECURE AI SETUP
# ==========================================
# This automatically loads your API key from the secret .env file!
load_dotenv() 

# Initialize the Gemini model (it will find the key automatically now)
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

# ==========================================
# 1. SYSTEM STATE
# ==========================================
class AgentState(TypedDict):
    task: str
    plan: List[str]
    current_step: int
    results: Annotated[list, operator.add] 
    status: str 
    errors: List[str]

# ==========================================
# 2. NODES (AGENTS)
# ==========================================
def orchestrator(state: AgentState):
    if not state['plan']:
        plan = ["Validate Data", "Setup Payroll", "Update ERP System", "Notify Stakeholders"]
        return {"plan": plan, "current_step": 0, "status": "processing", "errors": []}
    
    if state['status'] == "success":
        return {"current_step": state['current_step'] + 1, "status": "processing", "errors": []}
        
    return {"status": "processing"}

def executor(state: AgentState):
    step = state['plan'][state['current_step']]
    task = state['task']
    
    print(f"\n[EXECUTOR] Asking LLM to figure out how to do: '{step}'...")
    
    prompt = f"You are an AI enterprise agent. The overall goal is '{task}'. Your specific current step is '{step}'. Write a single, brief sentence describing the action you took to complete this step."
    
    try:
        response = llm.invoke(prompt)
        llm_action_description = response.content.strip()
        
        return {"results": [f"LLM Action: {llm_action_description}"], "status": "success"}
    except Exception as e:
        return {"errors": [f"LLM API Failure: {str(e)}"], "status": "failure"}

def payroll_agent(state: AgentState):
    step = state['plan'][state['current_step']]
    
    if len(state['errors']) == 0:
        return {"errors": ["Missing Bank Routing Number"], "status": "failure"}
    
    return {"results": [f"Completed: {step} (Bank Info Secured)"], "status": "success"}

# ==========================================
# 3. ROUTING & LOGIC
# ==========================================
def task_router(state: AgentState):
    step = state['plan'][state['current_step']]
    if step == "Setup Payroll":
        return "payroll_agent"
    return "executor"

def auditor(state: AgentState):
    if state['status'] == "failure":
        print(f"⚠️ Failure detected: {state['errors'][-1]}. Rerouting for self-correction...")
        return "re-try"
    
    if state['current_step'] >= len(state['plan']) - 1:
        return "complete"
    
    return "continue"

# ==========================================
# 4. BUILD THE GRAPH
# ==========================================
workflow = StateGraph(AgentState)

workflow.add_node("planner", orchestrator)
workflow.add_node("executor", executor)
workflow.add_node("payroll_agent", payroll_agent) 

workflow.set_entry_point("planner")

workflow.add_conditional_edges("planner", task_router, {"payroll_agent": "payroll_agent", "executor": "executor"})
workflow.add_conditional_edges("executor", auditor, {"re-try": "planner", "continue": "planner", "complete": END})
workflow.add_conditional_edges("payroll_agent", auditor, {"re-try": "planner", "continue": "planner", "complete": END})

app = workflow.compile()

# ==========================================
# EXECUTION
# ==========================================
if __name__ == "__main__":
    print("--- INITIATING AI-POWERED WORKFLOW ---\n")
    inputs = {"task": "Onboard New Enterprise Client", "plan": [], "current_step": 0, "results": [], "errors": []}
    
    for output in app.stream(inputs):
        for node_name, state_update in output.items():
            if "results" in state_update and len(state_update["results"]) > 0:
                print(f"✅ {node_name.upper()} finished. Output: {state_update['results'][-1]}")