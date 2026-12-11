from hr_assistant.guardrails import REFUSAL_MESSAGE
from hr_assistant.pipeline import ask, build_hr_assistant


def test_ask_returns_answer():
    agent = build_hr_assistant()
    answer = ask(agent, "How many paid annual leave days do I get?")

    assert answer.strip()
    assert answer != REFUSAL_MESSAGE