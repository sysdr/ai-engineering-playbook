"""spoke-see: screenshot questions at three resolutions, and PDFs routed by whether they have text."""

from __future__ import annotations

import argparse

from .ask import sweep
from .docs import route, samples


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-see")
    p.add_argument("--live", action="store_true")
    p.add_argument("--save", help="folder to write the screenshots and PDFs to")
    a = p.parse_args(argv)
    if a.save:
        import pathlib
        from .screens import SCREENS, draw
        out = pathlib.Path(a.save)
        out.mkdir(parents=True, exist_ok=True)
        for i in range(len(SCREENS)):
            draw(i).save(out / f"screen-{i}.png")
        for name, pdf in samples():
            (out / f"{name}.pdf").write_bytes(pdf)
    print("20 questions about 10 phone screenshots (1179 x 2556)"
          + (" (live)" if a.live else " (simulated model)"))
    print(f"{'long edge':>9s} {'right':>6s} {'misread':>8s} {'asked again':>11s} {'tokens':>7s} "
          f"{'$ per 1,000 images':>19s}")
    for r in sweep(live=a.live):
        print(f"{r['edge']:9d} {r['right']:6d} {r['wrong']:8d} {r['unreadable']:11d} {r['tokens']:7.0f} "
              f"{r['usd_1k']:19.2f}")
    print("\nPDF routing")
    for name, pdf in samples():
        r = route(pdf)
        print(f"{name:10s} -> {r['path']:5s}  {r['tokens']:5d} tokens")


if __name__ == "__main__":
    main()
