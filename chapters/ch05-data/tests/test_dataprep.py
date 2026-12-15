import pandas as pd
import pytest

from spoke_dataprep import clean, joinsplit, messy


@pytest.fixture(scope="module")
def cleaned():
    raw = messy.make()
    good, quarantine = clean.clean(raw)
    return raw, good, quarantine


def test_one_row_per_ticket_and_nothing_silently_lost(cleaned):
    raw, good, quarantine = cleaned
    assert good["ticket_id"].is_unique
    assert len(good) + len(quarantine) + good.attrs["duplicates"] == len(raw)
    assert set(good["ticket_id"]) | set(quarantine["ticket_id"]) == set(raw["ticket_id"])


def test_cleaned_values_match_the_source_system_exactly(cleaned):
    _, good, _ = cleaned
    truth = messy.truth().set_index("ticket_id").loc[good["ticket_id"]]
    assert (truth["service"].to_numpy() == good["service"].to_numpy()).all()
    assert (truth["price_usd"].to_numpy() == good["price_usd"].to_numpy()).all()
    assert (pd.to_datetime(truth["opened"]).to_numpy() == good["opened"].to_numpy()).all()


def test_every_cents_typo_is_quarantined_not_guessed(cleaned):
    raw, _, quarantine = cleaned
    truth = messy.truth().set_index("ticket_id")
    num = pd.to_numeric(raw["price_usd"], errors="coerce")
    cents = set(raw.loc[num.to_numpy() == truth.loc[raw["ticket_id"], "price_usd"].to_numpy() * 100,
                        "ticket_id"])
    flagged = set(quarantine.loc[quarantine["reason"].str.contains("cents"), "ticket_id"])
    assert cents and cents == flagged


def test_join_keeps_every_ticket_and_marks_walk_ins(cleaned):
    _, good, _ = cleaned
    joined = joinsplit.join_customers(good, joinsplit.customers())
    assert len(joined) == len(good)
    assert joined["walk_in"].sum() == good["customer_id"].isna().sum()


def test_join_refuses_a_customer_table_with_repeats(cleaned):
    _, good, _ = cleaned
    cust = joinsplit.customers()
    with pytest.raises(pd.errors.MergeError):
        joinsplit.join_customers(good, pd.concat([cust, cust.head(1)]))


def test_random_rows_leak_customers_but_a_customer_split_does_not(cleaned):
    _, good, _ = cleaned
    tr = good.sample(frac=0.8, random_state=0)
    assert joinsplit.shared_customers(tr, good.drop(tr.index)) > 50
    tr, te = joinsplit.split_by_customer(good)
    assert joinsplit.shared_customers(tr, te) == 0
    assert 0.15 < len(te) / len(good) < 0.3


def test_customer_split_is_stable_when_new_rows_arrive(cleaned):
    _, good, _ = cleaned
    _, te_small = joinsplit.split_by_customer(good.head(400))
    _, te_all = joinsplit.split_by_customer(good)
    assert set(te_small["ticket_id"]) <= set(te_all["ticket_id"])


def test_time_split_has_nothing_from_the_future_in_train(cleaned):
    _, good, _ = cleaned
    tr, te = joinsplit.split_by_time(good, "2026-07-01")
    assert tr["opened"].max() < pd.Timestamp("2026-07-01") <= te["opened"].min()
