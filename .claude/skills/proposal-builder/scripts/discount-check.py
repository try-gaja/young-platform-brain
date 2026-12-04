#!/usr/bin/env python3
"""Is this price inside the discount rules? Arithmetic, so it is code.

Runs at stop 3 of `proposal-builder`, once per discounted line. The bands, the floor
and the items never discounted are read from the discount rules page by the run and
passed here; this script only computes and compares, so it holds no company truth.

    python3 .claude/skills/proposal-builder/scripts/discount-check.py --list 30000 --offered 25500 \
        [--band "10=Account executive"] [--band "20=Head of sales"] [--floor 22000] \
        [--item "Onboarding fee" --never "Onboarding fee"]

Prints the discount and one VERDICT line:

    VERDICT: none          no discount
    VERDICT: inside        inside a band, with the role that approves it
    VERDICT: outside       above every band: not inside the rules
    VERDICT: below-floor   under the floor, whatever the band
    VERDICT: never         the item is listed as never discounted
    VERDICT: no-rules      no band given: the page holds none, so approval is needed

Everything but `none` and `inside` is written in the proposal as pending approval,
never as agreed. Exit 0 always; exit 2 on input it cannot read.
"""
import argparse
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", type=float, required=True, help="list price of the line")
    ap.add_argument("--offered", type=float, required=True, help="price offered for the line")
    ap.add_argument("--band", action="append", default=[], help='"<max percent>=<who approves>"')
    ap.add_argument("--floor", type=float)
    ap.add_argument("--item", default="")
    ap.add_argument("--never", action="append", default=[], help="an item never discounted")
    a = ap.parse_args()
    if a.list <= 0 or a.offered < 0:
        print("list price must be above zero and the offered price not negative", file=sys.stderr)
        sys.exit(2)
    try:
        bands = sorted((float(b.split("=", 1)[0].strip().rstrip("%")), b.split("=", 1)[1].strip()) for b in a.band)
    except (IndexError, ValueError):
        print('a band is "<max percent>=<who approves>", such as "10=Account executive"', file=sys.stderr)
        sys.exit(2)
    off = a.list - a.offered
    pct = round(100 * off / a.list, 1)
    print(f"Discount {pct}% ({off:g} off a list price of {a.list:g}, offered {a.offered:g}).")
    if off <= 0:
        print("VERDICT: none")
        return
    if a.item and a.item.strip().lower() in (n.strip().lower() for n in a.never):
        print(f"VERDICT: never. {a.item} is listed as never discounted.")
        return
    if a.floor is not None and a.offered < a.floor:
        print(f"VERDICT: below-floor. The floor is {a.floor:g}.")
        return
    if not bands:
        print("VERDICT: no-rules. No band was given, so the discount needs approval.")
        return
    for top, who in bands:
        if pct <= top:
            print(f"VERDICT: inside. The band up to {top:g}%, approved by {who}.")
            return
    print(f"VERDICT: outside. Above every band, the widest is {bands[-1][0]:g}%.")


if __name__ == "__main__":
    main()
