# What each library already tests

Checked on 26 December 2026 by reading each project's source at the commit given. If a project
already verifies itself, we say so and claim nothing for it.

| | python-sgp4 | `sgp4` (Rust) | Orekit | satellite.js |
|---|---|---|---|---|
| Commit read | [`8e234f8`](https://github.com/brandon-rhodes/python-sgp4/tree/8e234f81a93b226689a8b67d80a4f1a82be7439b) | [`66b6318`](https://github.com/neuromorphicsystems/sgp4/tree/66b63188adf59d3351abd3d081db4683270f2d54) | [`456fa36`](https://github.com/CS-SI/Orekit/tree/456fa3608379ef47a5b0fd3ca374c3d8c0531a70) | [`696b363`](https://github.com/shashwatak/satellite-js/tree/696b363d76278c2ad6ceff6ca1da335947dbdede) |
| Ships official reference output | yes, Vallado's C++ output | yes, transcribed to TOML | yes, a subset | no |
| Tests against it | yes | yes | yes | no |
| Cases | 33 of 33 | 33 of 33 | 29 of 33 | none |
| Position tolerance | 2 × 10⁻⁷ km per axis | 10⁻⁶ km per axis | 2 × 10⁻⁶ km (norm) | not applicable |
| Which mode its reference data follows | improved | AFSPC | improved | not applicable |
| When it runs | every push to master and pull request, on Linux, Windows and macOS | every push | GitLab, every pipeline | not applicable |

Notes:

- **python-sgp4** compares all 700 lines of its reference file, checks the expected error codes,
  and already knows about the stale row of satellite 33334 ("Use previous data line").
- **Rust** records 33334 correctly as an error, and its authors had already corrected the
  malformed official lines in their copy. After satellites 28872, 29141 and 20413 (second run)
  decay, the test data simply ends.
- **Orekit** leaves out 33333, 33334, 33335 and the second listing of 20413.
- **satellite.js** has a test over 25,975 real catalogue entries. Its expected values began as
  snapshots of the library's own output, so it catches change rather than error. It is a
  separate command (`npm run test:catalog`), not part of `npm test`, and the only test
  configuration in the repository is for Travis CI. An older page that compared against the
  official set in a browser (`sgp4_verification`, 2013) was removed in March 2026.

## What follows from this

Three of the four already verify themselves, so "we verified python-sgp4" would be an empty
claim. What we have not seen stated anywhere is this: **the projects test against two different
answers.** python-sgp4 and Orekit hold themselves to improved mode, Rust to AFSPC mode, and each
calls it the official result. On satellite 23599 those answers are 0.96 km apart. That is not a
fault in any of them. It is a property of the test set, and it is trap 2.

So the ladder makes one kind of statement: this version, in this mode, on the same inputs, at
the same tolerance, agrees or differs, case by case.

If something here is wrong or out of date, please open an issue. We would rather be corrected.
