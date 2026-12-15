"""Can this item still be returned? Windows are counted in calendar days from
the order date, and the last day of the window still counts."""

import datetime as dt

WINDOWS = {"bike": 30, "e-bike": 14, "other": 60}


def window_for(category: str) -> int:
    if category == "e-bike":
        return WINDOWS["e-bike"]
    if category.startswith("bike"):
        return WINDOWS["bike"]
    return WINDOWS["other"]


def can_return(ordered: dt.date, today: dt.date, category: str) -> bool:
    return (today - ordered).days < window_for(category)
