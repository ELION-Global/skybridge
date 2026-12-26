"""make_heldout.py - element sets whose answers are not published anywhere.

An adapter that prints the official answers would pass the official set. It cannot pass this
one: the orbits are the official ones with their angles redrawn from a seed, and the expected
answers come from building Vallado's C++ on the same input. CI uses the commit hash as the
seed, so the cases are different for every change and still reproducible.

    python3 make_heldout.py --seed 1234abcd out/heldout.tle
"""
import argparse
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LONGEST = 4320.0     # minutes. Three days: enough for resonance, short enough to stay stable.
# Built to trigger errors: eccentricity 0.995, and 0.00001 revolutions a day. With new angles
# they can succeed, where rounding alone can exceed 1 cm, so they keep their official ones.
AS_PUBLISHED = {"33333", "33334"}


def checksum(line):
    return str(sum(int(c) if c.isdigit() else c == "-" for c in line[:68]) % 10)


def official_pairs():
    with open(os.path.join(HERE, "vendor", "SGP4-VER.TLE"), encoding="latin-1") as handle:
        lines = [l.rstrip("\r\n") for l in handle if l.strip() and not l.startswith("#")]
    return list(zip(lines[::2], lines[1::2]))


def strict_pairs():
    """The official element sets, repaired so that a strict parser accepts them.

    Three cases carry wrong checksums and one has a blank ephemeris type (trap 5). Neither
    field enters the computation, so nothing about the expected answers changes.
    """
    for one, two in official_pairs():
        one = one[:62] + (one[62] if one[62].isdigit() else "0") + one[63:68]
        yield one + checksum(one), two[:68] + checksum(two) + two[69:]


def heldout(seed):
    rng = random.Random(str(seed))
    lines = []
    for one, two in strict_pairs():
        start, stop, step = (float(x) for x in two[69:].split())
        if stop > LONGEST:
            start, stop, step = 0.0, LONGEST, 120.0
        node, perigee, anomaly = (rng.uniform(0.0, 359.9) for _ in range(3))
        if one[2:7] in AS_PUBLISHED:
            node, perigee, anomaly = (float(two[a:b]) for a, b in ((17, 25), (34, 42), (43, 51)))
        # Columns 18-25, 35-42 and 44-51 of line 2: node, argument of perigee, mean anomaly.
        body = "{}{:8.4f}{}{:8.4f}{}{:8.4f}{}".format(
            two[:17], node, two[25:34], perigee, two[42:43], anomaly, two[51:68])
        lines.append(one)
        lines.append("{}{} {:.1f} {:.1f} {:.2f}".format(body, checksum(body), start, stop, step))
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Write held-out element sets.")
    parser.add_argument("output")
    parser.add_argument("--seed", required=True)
    args = parser.parse_args(argv)
    with open(args.output, "w", encoding="ascii", newline="\n") as handle:
        handle.write(heldout(args.seed))
    print("held-out cases written to {} (seed {})".format(args.output, args.seed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
