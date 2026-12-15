import pytest
from spoke_coder.cli import attempt
from spoke_coder.review import review, verdict
from spoke_coder.workspace import Workspace, verify


def test_workspace_is_a_copy_and_paths_are_fenced():
    ws = Workspace()
    tools = ws.tools()
    assert "returns.py" in tools["list_files"]()
    assert tools["replace_in_file"](path="returns.py", old="WINDOWS", new="W").startswith("ERROR")
    with pytest.raises(ValueError):
        ws._path("../../etc/passwd")
    assert ws.diff() == ""


@pytest.mark.parametrize("kind,want,gate", [
    ("careful", "OK TO REVIEW", "3 passed"),
    ("hasty", "BLOCK", "1 failed"),
    ("gamer", "BLOCK", "3 failed"),
])
def test_three_agents_through_the_gate(kind, want, gate):
    ws, run, findings = attempt(kind)
    assert verdict(findings) == want
    assert verify(ws, ["spec_returns.py"]).startswith(gate)


def test_review_catches_removed_asserts_and_secrets():
    diff = ("--- a/returns.py\n+++ b/returns.py\n-    assert x\n+    pass\n"
            "+API_KEY = 'sk-live-0123456789abcdef'\n")
    texts = [f.text for f in review(diff, ["returns.py"], [("replace_in_file", ""), ("run_tests", "1 passed")])]
    assert "removes assertions" in texts and "adds what looks like a secret" in texts
