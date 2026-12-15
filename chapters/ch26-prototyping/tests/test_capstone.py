import re
from playbook import llm
from spoke_capstone.decide import Bars, decide
from spoke_capstone.report import capstone, render


def test_decide():
    assert decide(0.9, 0.01, 2.0, 0, ceiling=0.95)[0] == "build"
    assert decide(0.6, 0.01, 2.0, 0, ceiling=0.95)[0] == "iterate"
    assert decide(0.6, 0.01, 2.0, 0, ceiling=0.70)[0] == "stop"
    verdict, why = decide(0.9, 0.01, 2.0, 2, ceiling=0.95)
    assert verdict == "iterate" and "2 severe failures" in why


def fake(msgs):
    """Answers from the first source, citing it; abstains when the sources are off-topic."""
    user = msgs[-1]["content"]
    if msgs[0]["content"].startswith("Rewrite"):
        return user
    m = re.search(r'<source n="1" doc="[\w-]+">\n(.+?)\n', user)
    line = m.group(1).lstrip("# ") if m else ""
    return f"{line} [1]." if line else "NO_ANSWER"


def test_capstone_report_offline():
    with llm.use(llm.FakeLLM(fake)):
        rows = capstone(answer_questions=True, threshold=0.6)
    table = render(rows)
    names = {n: ok for n, ok, _ in rows}
    assert names["Recall@5 >= 0.80 on 50 questions"] and names["Users only retrieve what they may see"]
    assert names["Streaming UI with sources and feedback"] and names["Every answer cited"]
    assert "| Pass bar | Result | Evidence |" in table
