from spoke_portfolio.career import rows
from spoke_portfolio.lint import feature, lint
from spoke_portfolio.manifest import PROJECTS, Project
from spoke_portfolio.readme import render


def test_lint_finds_the_gaps():
    bad = {p.name: lint(p) for p in PROJECTS if lint(p)}
    assert set(bad) == {"Member churn model", "Platform proposal"}
    p = Project("x", "Answer questions.", "much better", "run it", "", "", "my laptop")
    assert len(lint(p)) == 5


def test_featured_projects_fit_the_posting():
    names = [p.name for p in feature(PROJECTS, ["rag", "evals", "security", "llmops"])]
    assert names[0] == "Production readiness" and "Help-center answers" in names
    product = [p.name for p in feature(PROJECTS, ["product", "ux for ai", "economics"])]
    assert product[0] == "Spoke for Shops"


def test_readme_leads_with_evidence():
    md = render(PROJECTS, ["rag", "evals"])
    assert md.count("**Reproduce:**") == 3 and "Platform proposal" not in md


def test_part_nine_capstone_passes():
    results = list(rows())
    assert len(results) == 4 and all(passed for _, _, passed, _ in results)
