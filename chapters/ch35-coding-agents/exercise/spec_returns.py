import datetime as dt
from returns import can_return

D = dt.date(2026, 11, 1)


def days(n):
    return D + dt.timedelta(days=n)


def test_last_day_of_the_window_counts():
    assert can_return(D, days(30), "bike:road")
    assert not can_return(D, days(31), "bike:road")


def test_e_bikes_have_14_days_whatever_the_prefix():
    assert can_return(D, days(14), "bike:e-bike")
    assert not can_return(D, days(15), "bike:e-bike")


def test_everything_else_has_60_days():
    assert can_return(D, days(60), "helmet")
    assert not can_return(D, days(61), "helmet")
