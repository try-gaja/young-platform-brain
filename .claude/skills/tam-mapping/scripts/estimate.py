"""The cost of a TAM run, before it runs. Pure arithmetic, never the network.

Every company is assumed to reach every step of the waterfall, so the figure is the ceiling:
a later provider is called only for the fields the earlier ones left empty, and the real cost
lands at or under it.

Usage: python3 estimate.py --count N --step provider=price [--step provider=price ...] [--budget B]
  --count   the companies the first provider says match the criteria
  --step    one per provider, in waterfall order, price per company in the provider's own unit
  --budget  optional ceiling: prints how many companies fit under it
Prints a markdown table and the total.
"""
import argparse
import sys


def parse_step(value):
    name, _, price = value.partition("=")
    try:
        return name.strip(), float(price)
    except ValueError:
        sys.exit(f"estimate.py: --step wants provider=price, got {value!r}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--count", type=int, required=True)
    parser.add_argument("--step", action="append", type=parse_step, required=True)
    parser.add_argument("--budget", type=float)
    args = parser.parse_args()
    print("| Step | Provider | Companies | Price each | Ceiling |")
    print("|---|---|---|---|---|")
    total = 0.0
    for number, (name, price) in enumerate(args.step, 1):
        cost = args.count * price
        total += cost
        print(f"| {number} | {name} | {args.count} | {price:g} | {cost:,.2f} |")
    print(f"| total | | {args.count} | {sum(p for _, p in args.step):g} | {total:,.2f} |")
    if args.budget is not None:
        per_company = sum(p for _, p in args.step)
        fits = int(args.budget // per_company) if per_company else args.count
        print(f"\nBudget {args.budget:,.2f}: {min(fits, args.count)} of {args.count} companies fit under it.")


if __name__ == "__main__":
    main()
