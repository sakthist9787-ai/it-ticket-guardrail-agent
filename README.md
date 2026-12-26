# IT Ticket Agent with Human Approval and Guardrails

A LangGraph agent using llama3.2 through Ollama. It drafts IT tickets and waits for human approval before creating them.

- Blocks requests matching simple password or ID number patterns
- Creates a ticket only after the user types yes
- The ticket system is simulated (ServiceNow-style), not a real connection

## Run it
1. ollama pull llama3.2
2. pip install -r requirements.txt
3. python agent.py

## Tests
python -m pytest -v (4 tests, using a fake model)
