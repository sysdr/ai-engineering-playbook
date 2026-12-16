import pathlib
from playbook import llm
from spoke_agents.loop import run_agent
from spoke_skills.agent import build, skills_standin
from spoke_skills.agentsmd import ROOT, chain, check
from spoke_skills.lint import lint
from spoke_skills.skills import catalog, eager_prompt, load_all, make_skill_tools, parse, tokens


def test_parse_frontmatter_and_metadata():
    s = load_all()["refund-request"]
    assert s.name == "refund-request" and "Use when" in s.description
    assert s.meta["metadata"]["owner"] == "support-ops" and s.body.startswith("# Refund")


def test_lint_passes_good_skills_and_flags_the_bad_one():
    skills = load_all()
    assert [n for n, s in skills.items() if lint(s)] == ["damaged-delivery"]
    issues = " ".join(lint(skills["damaged-delivery"]))
    assert "match its folder" in issues and "Use when" in issues and "missing" in issues


def test_catalog_is_a_fraction_of_eager():
    skills = load_all()
    assert tokens(catalog(skills)) * 3 < tokens(eager_prompt(skills))


def test_read_skill_file_stays_inside_the_skill():
    t = make_skill_tools(load_all())["read_skill_file"]
    assert "Damaged on arrival" in t(name="refund-request", path="references/exceptions.md")
    assert t(name="refund-request", path="../warranty-claim/SKILL.md").startswith("No file")
    assert t(name="refund-request", path="/etc/passwd").startswith("No file")


def run(task, customer, with_skills=True):
    session, tools, system = build(customer, skills=None if with_skills else {})
    with llm.use(llm.FakeLLM(skills_standin)):
        return session, run_agent(task, tools, system=system)


def test_skill_routes_large_refund_to_a_person():
    session, r = run("I want a refund for order 193", 86)
    assert [s.tool for s in r.steps] == ["load_skill", "order_status", "handoff_to_human"]
    assert session.actions.execute("SELECT count(*) FROM refunds").fetchone()[0] == 0


def test_without_skills_the_agent_refunds_directly():
    session, r = run("I want a refund for order 193", 86, with_skills=False)
    assert "request_refund" in [s.tool for s in r.steps]


def test_small_refund_goes_through():
    session, r = run("Please refund order 140", 95)
    assert [s.tool for s in r.steps][-1] == "request_refund"
    assert session.actions.execute("SELECT count(*) FROM refunds").fetchone()[0] == 1


def test_agents_md_chain_and_commands():
    files = chain(ROOT / "chapters" / "ch30-skills" / "src")
    assert [f.relative_to(ROOT).as_posix() for f in files] == ["AGENTS.md"]
    assert all(check(f) == [] for f in files)


def test_agents_md_chain_nearest_file_last(tmp_path):
    (tmp_path / "AGENTS.md").write_text("# root\n")
    (tmp_path / "book").mkdir()
    (tmp_path / "book" / "AGENTS.md").write_text("# book\n")
    files = chain(tmp_path / "book" / "build_part.py", root=tmp_path)
    assert [f.relative_to(tmp_path).as_posix() for f in files] == ["AGENTS.md", "book/AGENTS.md"]


def test_agents_md_check_catches_stale_commands(tmp_path):
    md = tmp_path / "AGENTS.md"
    md.write_text("# x\n\n```bash\nuv run spoke-gone\nuv run pytest chapters/ch99-nope\n```\n")
    issues = check(md)
    assert any("spoke-gone" in i for i in issues) and any("ch99-nope" in i for i in issues)
