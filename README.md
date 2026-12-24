# AI Travel & Policy Assistant

An AI-powered Travel & Policy Assistant built with **Python, Sentence Transformers, FAISS, RAG, custom tools, MCP server, conversational memory, and a Flask web dashboard**.

## Features
- **Policy Ingestion & Chunking** (`src/ingestion.py`): Loads, cleans, attaches metadata, and chunks 7 company policy `.txt` files.
- **Embeddings & Vector Store** (`src/embeddings.py`): Uses `all-MiniLM-L6-v2` and local **FAISS** (`data/vector_store/`) for semantic search.
- **RAG Pipeline** (`src/rag.py`): Retrieves top relevant policy chunks with similarity threshold gating to prevent hallucinations and provide source attribution.
- **Custom Tools** (`src/tools.py`):
  - `check_employee_eligibility(employee_id)`
  - `validate_trip(employee_id, trip_type, amount, time)`
  - `calculate_reimbursement(trip_amount, policy_limit)`
- **Agent Router** (`src/agent.py`): Routes queries between RAG, tools, or combined RAG + tool validation.
- **Conversational Memory** (`src/memory.py`): Tracks per-session history for follow-up questions.
- **MCP Server** (`mcp/server.py`): Exposes the three tools with discovery (`list_tools`) and invocation (`call_tool`).
- **Flask Web Dashboard** (`app/app.py`): Clean UI with Employee ID input, policy source display, action badge, conversation history, and error handling.

## Project Structure
```text
uber-ai-travel-policy-assistant/
├── app/
│   ├── app.py
│   ├── static/css/style.css
│   ├── static/js/app.js
│   └── templates/index.html
├── data/
│   ├── company_policy/       # 7 policy .txt files
│   ├── employees.csv         # Fictional employee dataset
│   └── vector_store/         # Saved FAISS index & chunks
├── mcp/
│   └── server.py
├── src/
│   ├── agent.py
│   ├── embeddings.py
│   ├── ingestion.py
│   ├── memory.py
│   ├── rag.py
│   └── tools.py
├── tests/
│   └── test_cases.md
└── requirements.txt