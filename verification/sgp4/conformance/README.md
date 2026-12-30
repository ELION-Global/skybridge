# The conformance ladder

One rung per SGP4 library. A rung is a folder holding a small adapter that calls the library,
and CI decides whether it holds. Nobody has to read numbers to know if a rung is right.

| Library | Mode | Agrees | Differs | Rung |
|---|---|---|---|---|
| satellite.js 7.2.0 | improved | all 33 cases, 665 states, within 0.01 mm | none | [`satellite-js`](satellite-js/) |
| python-sgp4 2.27 (pure Python) | AFSPC and improved | all 33 cases, 665 states per mode, within 0.07 mm | none | [`python-sgp4`](python-sgp4/) |
| `sgp4` (Rust) 2.4.0 | AFSPC | | | [open task](https://github.com/ELION-Global/skybridge/issues?q=is%3Aissue+label%3A%22conformance+rung%22) |
| Orekit 14.0 | improved | | | [open task](https://github.com/ELION-Global/skybridge/issues?q=is%3Aissue+label%3A%22conformance+rung%22) |

This is a list of results against reference files. It is not a ranking of projects, and most of
these projects already test themselves: see [`SELF_TESTS.md`](SELF_TESTS.md).

## What a rung proves, and what it does not

It proves that this version of the library, called this way, reproduces the official files to
within 1 cm (see [the harness](../README.md) for why 1 cm). It does **not** prove accuracy: a
real TLE is about 1 km from the satellite at epoch. Every rung repeats this in its own words.

## Add a rung

Create `conformance/<library>/` with two things.

**`rung.json`**

```json
{
  "library": "satellite.js",
  "version": "7.2.0",
  "modes": ["improved"],
  "setup": ["npm", "ci", "--ignore-scripts"],
  "run": ["node", "propagate.mjs", "{tle}", "{out}", "{mode}"],
  "differs": {},
  "doesNotProve": "What a reader might wrongly conclude."
}
```

- `modes`: `afspc`, `improved` or both. Trap 2 explains why this matters.
- `setup` and `run` execute in the rung's folder. Pin the library exactly, with a lock file where
  the language has one.
- `differs`: cases that are known to differ, each with the reason, for example
  `{"28872": "reports a state after decay"}`. The second listing of 20413 is `20413#2`. CI
  requires exactly these cases to differ, so a difference can neither hide nor quietly go away.

**An adapter**, as short as you can make it. It reads `{tle}`: pairs of element-set lines, with
start, stop and step in minutes after column 69 of the second line. It writes `{out}`:

```
00005 xx
       0.00000000    7022.46529266   -1400.08296755       0.03995155  1.893841015  6.405893759  4.534807250
     360.00000000   -7154.03120202   -3783.17682504   -3536.19412294  4.741887409 -4.151817765 -2.093935425
# *** error: t:= 494.202867 *** code = 1
```

A header per case; then minutes, position in km (TEME, 8 decimals), velocity in km/s (9
decimals), separated by spaces. Always write the epoch row first, even when the span starts
elsewhere, then every step, then the stop time itself. If the library reports an error, write
an error line and move to the next case.

## Check it

```sh
cd verification/sgp4
python3 conformance/run_rung.py <library>
```

Exit code 0 means it holds. This runs:

1. **the official cases**, against every reference file in the same mode;
2. **mutations**: your own result damaged on purpose (a coordinate moved 2 cm, a row dropped, the
   two runs of 20413 merged, a state invented for 33334, the wrong mode). Every one must be
   noticed;
3. in CI, **held-out cases**: the same orbits with their angles redrawn, compared with a fresh
   build of Vallado's C++. The commit hash is the seed, so the answers exist nowhere in advance.
   An adapter that prints the official numbers fails here.

To run the third step yourself, build the driver as in [the harness README](../README.md) and
add `--heldout any-text`.

## What a reviewer still looks at

CI decides whether the numbers are right. It cannot tell whether the adapter really calls the
library it names, or whether it does something it should not. That is why adapters are short,
and why CI runs them without any secret.
