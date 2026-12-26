import re
from typing import TypedDict

from langchain_ollama import ChatOllama
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

llm = ChatOllama(model="llama3.2", temperature=0)


class State(TypedDict):
    request: str
    draft: str
    result: str


def guard(state: State):
    if re.search(r"\d{3}-\d{2}-\d{4}|password is", state["request"], re.I):
        return {"result": "Blocked: remove passwords or ID numbers."}
    return {"result": ""}


def draft(state: State):
    prompt = f"Write a one-line IT ticket title for: {state['request']}"
    return {"draft": llm.invoke(prompt).content}


def approve(state: State):
    answer = interrupt(f"Create this ticket? {state['draft']} (yes/no)")
    if answer.strip().lower() == "yes":
        return {"result": f"Ticket INC0001 created: {state['draft']}"}
    return {"result": "Cancelled. No ticket created."}


graph = StateGraph(State)
graph.add_node("guard", guard)
graph.add_node("draft", draft)
graph.add_node("approve", approve)
graph.add_edge(START, "guard")
graph.add_conditional_edges("guard", lambda s: END if s["result"] else "draft")
graph.add_edge("draft", "approve")
graph.add_edge("approve", END)
app = graph.compile(checkpointer=InMemorySaver())

if __name__ == "__main__":
    config = {"configurable": {"thread_id": "1"}}
    output = app.invoke({"request": input("Describe your IT problem: ")}, config)
    if "__interrupt__" in output:
        answer = input(output["__interrupt__"][0].value + " ")
        output = app.invoke(Command(resume=answer), config)
    print(output["result"])