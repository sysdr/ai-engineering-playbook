from spoke_spec.run import run
from spoke_spec.spec import SPEC, Case, Requirement, check, lint


def test_spec_is_clean():
    assert lint(SPEC) == []
    assert lint(SPEC + [Requirement("R8", "x", [Case("Shifter cable snapped.")])]) == [
        "R8: 1 cases, need 3", "R8: case also in R3"]


def test_checks():
    c = Case("q", must=[r"\?"], must_not=[r"\$"])
    assert check(c, "Where is it?") == []
    assert check(c, "That is $40.") == ["missing '\\\\?'", "has '\\\\$'"]


def test_versions():
    total = {v: sum(ok for ok, _ in run(v).values()) for v in ("v0", "v1", "v2")}
    assert total == {"v0": 3, "v1": 9, "v2": 21}
