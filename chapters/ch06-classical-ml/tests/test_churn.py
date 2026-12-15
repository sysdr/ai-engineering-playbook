import pytest

from spoke_churn import data, model


@pytest.fixture(scope="module")
def fitted():
    train, test = data.train_test()
    return {n: model.fit(m, train) for n, m in model.models().items()}, test


def test_snapshots_are_reproducible_and_imbalanced():
    a, _ = data.train_test()
    b, _ = data.train_test()
    assert a.equals(b)
    assert 0.08 < a["churned"].mean() < 0.18


def test_accuracy_flatters_the_model_that_does_nothing(fitted):
    models, test = fitted
    s = model.scorecard(models["always 'stays'"], test)
    assert s["accuracy"] > 0.85 and s["recall"] == 0 and s["roc_auc"] == 0.5


def test_real_models_beat_the_baseline_on_the_later_snapshot(fitted):
    models, test = fitted
    base = model.scorecard(models["always 'stays'"], test)
    for name in ("logistic regression", "gradient boosting"):
        s = model.scorecard(models[name], test)
        assert s["roc_auc"] > 0.72 and s["pr_auc"] > 2 * base["pr_auc"]
        assert s["brier"] < base["brier"]


def test_a_leaked_column_inflates_every_number():
    train, test = data.train_test()
    leaky = data.FEATURES + ["closed_account_ticket"]
    m = model.fit(model.models(model.NUMERIC + ["closed_account_ticket"])["gradient boosting"],
                  train, leaky)
    honest = model.fit(model.models()["gradient boosting"], train)
    assert model.scorecard(m, test, features=leaky)["pr_auc"] > \
        model.scorecard(honest, test)["pr_auc"] + 0.2


def test_the_money_threshold_beats_the_default(fitted):
    models, test = fitted
    (t, sent, value), rows = model.best_threshold(models["logistic regression"], test)
    at_half = next(r for r in rows if r[0] == 0.5)
    assert value >= at_half[2] and t != 0.5
    assert all(r[1] >= rows[i + 1][1] for i, r in enumerate(rows[:-1]))  # higher t, fewer offers
