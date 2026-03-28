# Agentic Enterprise Workflow Orchestrator

## Overview
This repository contains a fully autonomous, LLM-powered multi-agent system built with **LangGraph** and **Google Gemini**. It demonstrates how to handle complex enterprise workflows (like Client Onboarding) by utilizing a graph-based state machine where agents plan, execute, detect failures, and self-correct.

## Key Features
* **LangGraph State Machine:** Utilizes a graph architecture with nodes (Agents) and conditional edges (Logic) to pass a strict, auditable state.
* **LLM-Powered Execution:** The primary executor node dynamically queries a Large Language Model (Gemini 1.5 Flash) to generate context-aware actions rather than relying on hardcoded scripts.
* **Autonomous Self-Correction:** Includes an Auditor node that detects simulated system failures (e.g., missing bank routing numbers) and automatically loops the graph back for self-correction without human intervention.
* **Secure Architecture:** API keys are managed securely via `.env` environments, preventing accidental exposure.

## Setup Instructions
1. Clone the repository:
   `git clone https://github.com/yourusername/enterprise-agent-workflow.git`
2. Navigate to the directory:
   `cd enterprise-agent-workflow`
3. Install the required AI dependencies:
   `pip install -r requirements.txt`
4. Create a `.env` file in the root directory and add your Google Gemini API key:
   `GOOGLE_API_KEY=your_api_key_here`

## Running the Simulation
To execute the multi-agent workflow, run:
`python main.py`