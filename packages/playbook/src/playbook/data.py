"""Where the shared Spoke & Chain dataset lives."""
import os
import pathlib

def spoke_data() -> pathlib.Path:
    env = os.getenv("SPOKE_DATA")
    if env:
        return pathlib.Path(env)
    here = pathlib.Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / "data" / "spoke"
        if cand.is_dir():
            return cand
    raise FileNotFoundError("Set SPOKE_DATA to the repo's data/spoke folder")
