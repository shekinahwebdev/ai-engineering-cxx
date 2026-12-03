Goal:
Become proficient in AI Engineering.

Current focus:
Python refresh

challenge:
Started September 2026

Main areas:

- Python
- Machine Learning
- Deep Learning
- LLM Engineering
- RAG
- AI Agents
- Evaluation
- Production AI

# Learning python typing,classes,virtual,uv/pip,http, json,rest,apipytest,

### LEARNING VIRTUAL ENVIRONMENT MANAGEMENT WITH UV

# 1. Initialize a new project

uv init my-project
cd my-project

# 2. Add packages (auto-creates .venv, pyproject.toml, and uv.lock)

uv add requests

# 3. Run code without needing to manually activate the environment

uv run main.py

# 1. Create the virtual environment

python -m venv .venv

# 2. Activate it

source .venv/bin/activate # macOS/Linux
.venv\Scripts\Activate.ps1 # Windows PowerShell

# 3. Install packages & save dependencies

pip install requests
pip freeze > requirements.txt
