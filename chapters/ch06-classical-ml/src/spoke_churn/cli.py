"""spoke-churn: train three models on one snapshot, score them on the next, pick a threshold."""

from __future__ import annotations

import argparse

from . import data, model


def cmd_run(a):
    train, test = data.train_test()
    print(f"train: {len(train)} customers, {train['churned'].mean():.1%} lapsed; "
          f"test (six months later): {len(test)}, {test['churned'].mean():.1%} lapsed")
    print(f"{'model':22s} {'accuracy':>8s} {'precision':>9s} {'recall':>6s} {'ROC AUC':>7s} "
          f"{'PR AUC':>6s} {'Brier':>6s}")
    fitted = {}
    for name, m in model.models().items():
        fitted[name] = model.fit(m, train)
        s = model.scorecard(fitted[name], test)
        print(f"{name:22s} {s['accuracy']:>8.3f} {s['precision']:>9.3f} {s['recall']:>6.3f} "
              f"{s['roc_auc']:>7.3f} {s['pr_auc']:>6.3f} {s['brier']:>6.3f}")
    leaky = data.FEATURES + ["closed_account_ticket"]
    m = model.fit(model.models(model.NUMERIC + ["closed_account_ticket"])["gradient boosting"],
                  train, leaky)
    s = model.scorecard(m, test, features=leaky)
    print(f"{'+ leaked column':22s} {s['accuracy']:>8.3f} {s['precision']:>9.3f} {s['recall']:>6.3f} "
          f"{s['roc_auc']:>7.3f} {s['pr_auc']:>6.3f} {s['brier']:>6.3f}   <- too good to be true")
    (t, sent, value), rows = model.best_threshold(fitted["logistic regression"], test)
    at_half = next(r for r in rows if r[0] == 0.5)
    print(f"retention offer ($15, saves 30% of leavers worth $180): best threshold {t:.2f}, "
          f"{sent} offers, ${value:,.0f} net; at 0.50: {at_half[1]} offers, ${at_half[2]:,.0f}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-churn")
    sub = p.add_subparsers(required=True)
    sub.add_parser("run").set_defaults(fn=cmd_run)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
