"""Print boundary values for a numeric range (--min/--max) or a length limit (--length)."""

import argparse


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--min", type=int)
    parser.add_argument("--max", type=int)
    parser.add_argument("--length", type=int)
    args = parser.parse_args()
    if args.length is not None:
        values = {
            0: "empty",
            1: "one",
            args.length - 1: "one below the limit",
            args.length: "the limit",
            args.length + 1: "one above the limit",
        }
    elif args.min is not None and args.max is not None:
        values = {
            args.min - 1: "below the minimum",
            args.min: "the minimum",
            args.min + 1: "just above the minimum",
            (args.min + args.max) // 2: "the middle",
            args.max - 1: "just below the maximum",
            args.max: "the maximum",
            args.max + 1: "above the maximum",
        }
    else:
        parser.error("give --min and --max, or --length")
    for value, meaning in sorted(values.items()):
        print(f"{value}\t{meaning}")


main()
