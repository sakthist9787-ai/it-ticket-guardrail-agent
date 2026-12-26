from types import SimpleNamespace

import agent
from langgraph.types import Command


class FakeLLM:
    def invoke(self, prompt):
        return SimpleNamespace(content="Test ticket")


agent.llm = FakeLLM()


def start(text, thread):
    config = {"configurable": {"thread_id": thread}}
    return agent.app.invoke({"request": text}, config), config


def test_password_is_blocked():
    output, _ = start("My password is abc123", "a")
    assert output["result"].startswith("Blocked")


def test_waits_for_approval():
    output, _ = start("The printer is jammed", "b")
    assert "__interrupt__" in output
    assert not output["result"]


def test_yes_creates_ticket():
    _, config = start("The printer is jammed", "c")
    output = agent.app.invoke(Command(resume="yes"), config)
    assert "INC0001" in output["result"]


def test_no_cancels():
    _, config = start("The printer is jammed", "d")
    output = agent.app.invoke(Command(resume="no"), config)
    assert output["result"].startswith("Cancelled")