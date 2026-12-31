# SGP4 reference file formats

This document describes the official AIAA 2006-6753 SGP4 verification files
vendored in `vendor/`, as read by `verify_sgp4.py` and `check_output.py`.
It is documentation only: it changes no parser, tolerance, or reference data.
The set contains 33 test cases covering 32 unique satellites and 665 states.

## Files at a glance

| File | Role | Cases | States |
| --- | --- | ---: | ---: |
| `vendor/SGP4-VER.TLE` | Input element sets plus propagation windows | 33 | - |
| `vendor/tforverf.out` | Fortran reference output | 33 | 665 |
| `vendor/java_sgp4_ver.out` | Java reference output | 33 | 665 |
| `vendor/tmatverDec2015.out` | MATLAB reference output | 33 | 665 |

The three output files encode the same 665 states. They differ in numeric
formatting, not in the satellite order, propagation times, or state values.
A parser that reads one correctly should read all three identically.

## Input: `SGP4-VER.TLE`

Each case is three consecutive lines; there is no satellite-name line.

| Line | Content |
| --- | --- |
| 1 | TLE line 1: catalog number, epoch, drag terms, element-set number |
| 2 | TLE line 2: inclination, RAAN, eccentricity, argument of perigee, mean anomaly, mean motion, revolution number |
| 3 | Propagation window: `start stop step`, in minutes from the TLE epoch |

For example, satellite 5 is propagated from 0 to 4320 minutes in 360-minute
steps, and satellite 4632 from -5184 to -4896 minutes in 96-minute steps.
Negative times are therefore normal and must not be rejected or reordered.
The number of states in a case is `((stop - start) / step) + 1` when the
window divides evenly, as it does for every case in this file.

Lines 1 and 2 are fixed-column TLE lines, so fields must be read by column,
not by splitting on whitespace: adjacent fields can run together, signs and
implied decimal points are significant, and the final checksum digit is part
of the line. The catalog number appears on both lines and must agree.
Satellite 20413 appears twice, with different epochs and windows; that is
why 33 cases cover only 32 unique satellites. Cases are identified by
their position in the file as well as by catalog number, so a dictionary
keyed only by catalog number would silently drop one case.

## Output files

Each case starts with a header line, followed by one row per state:

```text
    5 xx
      0.00000000   7022.46529266  -1400.08296755 ...
    360.00000000  -7154.03120202  -3783.17682504 ...
```

The header is the catalog number followed by the literal marker `xx`.
It is the only reliable case boundary: do not infer boundaries from blank
lines, row counts, or a change in the time column, because windows may
start before the epoch and step sizes vary between cases.

Every state row begins with the same seven fields:

| # | Field | Unit | Meaning |
| ---: | --- | --- | --- |
| 1 | `tsince` | minutes | Time from the TLE epoch; 0 is the epoch state |
| 2 | `x` | km | Position, TEME frame |
| 3 | `y` | km | Position, TEME frame |
| 4 | `z` | km | Position, TEME frame |
| 5 | `vx` | km/s | Velocity, TEME frame |
| 6 | `vy` | km/s | Velocity, TEME frame |
| 7 | `vz` | km/s | Velocity, TEME frame |

Rows after the epoch row carry extra trailing columns (derived orbital
elements and calendar fields) that this project does not use. The epoch
row itself has only the seven fields above. Parsers must therefore read
the first seven fields of every row and ignore the rest, rather than
requiring a fixed number of columns per row. `check_output.py` uses the
same convention for candidate output: fields 2-4 are compared against
the reference position and fields 5-7 against the reference velocity.

## How the parsers read these files

`verify_sgp4.py` has two reading modes, selected by `--mode`:

| Mode | Meaning |
| --- | --- |
| `verif` | The window is read from line 3 of each `SGP4-VER.TLE` case |
| `manual` | The window comes from the `start`, `stop`, and `step` arguments |

In `verif` mode the propagator is stepped through exactly the window the
reference output was generated with, which is what makes the comparison
state-for-state. In `manual` mode the caller is responsible for matching
the reference times; a mismatch in start, stop, or step produces rows
that cannot be compared with the reference files at all.

## Traps

1. **Duplicate catalog number.** Satellite 20413 appears twice. Keying
   cases by catalog number alone loses a case; keep file order.
2. **Negative and uneven windows.** Start times can be negative and steps
   vary (for example 96, 120, 360, or 720 minutes). Never assume the
   first row is at time 0 in a `manual` run, or that steps are uniform
   across cases.
3. **The epoch row is shorter.** It has seven fields; later rows have
   extra trailing columns. Requiring equal column counts breaks parsing.
4. **Fixed-column TLE fields.** Whitespace splitting corrupts line 1 and
   line 2 fields that run together or carry implied decimal points.
5. **Header marker.** A case boundary is a line ending in `xx`, not a
   blank line. Blank lines may appear between cases and carry no meaning.

## Counts check

A correct parse yields 33 cases, 32 unique catalog numbers, and 665
states in total, in each of the three reference output files. If a parser
reports anything else, it has misread a boundary, a window, or the
duplicate 20413 case, and its comparison results should not be trusted.
