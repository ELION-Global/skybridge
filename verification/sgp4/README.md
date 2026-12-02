# SGP4 verification against three independent implementations

SGP4 is the standard model for predicting where a satellite is from its published
two-line element set (TLE). Getting it subtly wrong is easy and silent: a build can
run, produce plausible numbers and still be kilometres off. This suite proves that a
build of the reference SGP4 is correct, and reruns that proof in CI on every change.

## Result

A C++ build of Vallado's SGP4 (unmodified, see [`vendor/ATTRIBUTION.md`](vendor/ATTRIBUTION.md))
is propagated over the official verification set and compared, state vector by state
vector, with the official outputs of **three independently written implementations**:

| Reference | State vectors compared | Max position difference, Linux (GCC, CI) | Max position difference, Windows (MinGW-w64 GCC) | Max velocity difference | Result |
|---|---:|---:|---:|---:|---|
| Fortran | 666 | 9.0 × 10⁻⁸ km (0.09 mm) | 7.0 × 10⁻⁸ km (0.07 mm) | 0 | PASS |
| MATLAB | 666 | 1.2 × 10⁻⁷ km (0.12 mm) | 0 | 0 | PASS |
| Java | 650 | 1.2 × 10⁻⁷ km (0.12 mm) | 1.0 × 10⁻⁸ km (0.01 mm) | 0 | PASS |

The small platform differences are last-digit rounding in the 8-decimal printed output,
which varies between compilers and maths libraries. Every figure is at least 80 times
inside the tolerance, and CI enforces the tolerance on Linux for every change.

Tolerance: 1 × 10⁻⁵ km in position and 1 × 10⁻⁸ km/s in velocity, which is the limit of the
8 and 9 decimal digits the reference files publish. Where a case is meant to decay or fail
(error codes 1, 4 and 6), the build stops at exactly the same step as every reference.

Agreement with independently written implementations is the evidence; agreement with
itself would prove nothing.

## Three traps in the official test set

A naive comparison reports false failures. The harness handles each one explicitly:

1. **Satellite 20413 appears twice** with different element sets and time spans. Blocks are
   compared in file order; keying by satellite number would silently merge them.
2. **Satellite 23599 exists to expose the Lyddane/AcTan quadrant bug** beyond
   t = 280.5 min. A reference that differs there is showing the bug the case was written to
   expose, so those points are reported separately and must lie after 280.5 min.
3. **The MATLAB file ends with one unbroken line** holding a complete duplicate of
   satellite 08195's ephemeris. It is parsed out and checked as a bonus, not merged.

## Run it yourself

Requirements: a C++11 compiler and Python 3 (standard library only).

```sh
cd verification/sgp4
mkdir -p out
g++ -O2 -std=c++11 -Ivendor -o sgp4ver sgp4ver.cpp vendor/SGP4.cpp
./sgp4ver vendor/SGP4-VER.TLE out/tcppver.out
python3 verify_sgp4.py
```

The script exits with code 0 only if every comparison passes.

## Files

| File | Author | License |
|---|---|---|
| `sgp4ver.cpp` | Jissal Gigi ([@JISSAL-GIGI](https://github.com/JISSAL-GIGI)) | Apache-2.0 |
| `verify_sgp4.py` | Jissal Gigi ([@JISSAL-GIGI](https://github.com/JISSAL-GIGI)) | Apache-2.0 |
| `vendor/*` | David A. Vallado et al. | No license, free use with citation ([details](vendor/ATTRIBUTION.md)) |

`sgp4ver.cpp` is a portable replacement for the MSVC-only official `TestSGP4.cpp` driver.
It calls the vendored SGP4 functions without modification and reproduces the official
driver loop: WGS-72 gravity and AFSPC operation mode, as the official driver uses.

## Where this came from

The harness was written by [@JISSAL-GIGI](https://github.com/JISSAL-GIGI) for
SpectrumGuard-3U, a CubeSat RF-monitoring payload project, where satellite positions from
SGP4 are used to attribute detected emissions to catalogued objects. It is contributed
here as a general tool for anyone who needs to trust an SGP4 build.

## Ideas for contributors

- Run the same harness against other SGP4 implementations (for example the `sgp4` Python
  package or `satellite.js`) and publish the comparison.
- Add the improved (`'i'`) operation mode as a second verified configuration.
