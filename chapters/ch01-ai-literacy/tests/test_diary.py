from playbook import llm

from spoke_diary import diary
from spoke_diary.personas import persona_backend
from spoke_diary.redact import luhn_ok, redact


def test_redact_removes_contact_details_and_real_card_numbers_only():
    text, found = redact("Mail maya@example.com, call (415) 555-0142, card 4111 1111 1111 1111, order 48213")
    assert "@" not in text and "555" not in text and "4111" not in text
    assert "48213" in text
    assert found == ["EMAIL", "CARD", "PHONE"]


def test_long_order_numbers_that_fail_luhn_are_kept():
    assert not luhn_ok("1234567890123")
    assert redact("Order 1234567890123 is late")[1] == []


def test_prompts_are_redacted_before_any_assistant_sees_them():
    with llm.use(persona_backend()) as fake:
        diary.run(["careful"], [diary.TASKS[0]])
    sent = fake.calls[0][-1]["content"]
    assert "maya.park@example.com" not in sent and "555-0142" not in sent
    assert "[EMAIL]" in sent and "[PHONE]" in sent


def test_checks_separate_the_three_personas():
    with llm.use(persona_backend()):
        entries = diary.run(["confident", "careful", "terse"])
    board = diary.scoreboard(entries)
    assert board == {"confident": (7, 8), "careful": (8, 8), "terse": (3, 8)}
    price = {e.assistant: e.checks["no invented price"] for e in entries if e.task == "price"}
    assert price == {"confident": False, "careful": True, "terse": False}


def test_the_cli_writes_one_line_per_answer(tmp_path, capsys):
    from spoke_diary.cli import main
    main(["run", "--offline", "--out", str(tmp_path / "d.jsonl")])
    assert len((tmp_path / "d.jsonl").read_text().splitlines()) == 12
    assert "score    careful" in capsys.readouterr().out
