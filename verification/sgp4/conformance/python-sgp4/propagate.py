"""Run pure Python SGP4: python3 propagate.py TLE_FILE OUT_FILE afspc|improved."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "lib"))

from sgp4.earth_gravity import wgs72
from sgp4.io import twoline2rv
from sgp4.propagation import sgp4


def times(start, stop, step):
    """Match the verification driver: epoch first, then the span including its end."""
    if step <= 0:
        raise ValueError("time step must be positive")
    yield 0.0
    minutes = start - step if abs(start) > 1e-8 else start
    while minutes < stop:
        minutes = min(minutes + step, stop)
        yield minutes


def propagate(tle, out, mode):
    # Unlike Satrec.twoline2rv, sgp4.io.twoline2rv passes the mode to sgp4init.
    opsmode = {"afspc": "a", "improved": "i"}[mode]
    lines = (line for line in tle if line.strip() and not line.startswith("#"))
    for one in lines:
        two = next(lines)
        satellite = twoline2rv(one, two[:69], wgs72, opsmode)
        print(satellite.satnum_str, "xx", file=out)
        for minutes in times(*map(float, two[69:].split())):
            position, velocity = sgp4(satellite, minutes)
            if satellite.error:
                print(f"# *** error: t:= {minutes:.6f} *** code = {satellite.error}", file=out)
                break
            print(f"{minutes:17.8f}", *(f"{x:16.8f}" for x in position),
                  *(f"{x:12.9f}" for x in velocity), file=out)


if __name__ == "__main__":
    _, source, destination, mode = sys.argv
    with open(source, encoding="latin-1") as tle, open(destination, "w", encoding="ascii") as out:
        propagate(tle, out, mode)
