# System Architecture

## Overview
The system is built on **LangGraph**, treating the workflow as a cyclic graph. The state passed between nodes is a `TypedDict` that maintains the overall task, the step-by-step plan, execution results, and an immutable error log.

## Agent Roles (Nodes)
1. **Planner (Orchestrator):** Initializes the workflow, generates the step-by-step plan, and tracks progression.
2. **Executor (LLM Agent):** A dynamic node powered by Google Gemini. It reads the current task and step, and generates a contextual natural language response detailing how it completed the action.
3. **Payroll Agent:** A specialized worker node designed to handle highly specific, sensitive tasks, complete with simulated self-correction for missing data.
4. **Auditor:** The logic gatekeeper. It reviews the status of the previous node. If it detects a failure, it routes the graph back to the Planner for re-calculation. If successful, it routes forward.

## Graph Flow Diagram
```mermaid
graph TD
    Start([New Task]) --> Planner[Planner Node]
    Planner --> Router{Task Router}
    
    Router -- "Setup Payroll" --> Payroll[Payroll Agent Node]
    Router -- "Other Steps" --> Executor[LLM Executor Node]
    
    Executor --> Auditor{Auditor Node}
    Payroll --> Auditor
    
    Auditor -- "re-try" --> Planner
    Auditor -- "continue" --> Planner
    Auditor -- "complete" --> End([Workflow Complete])