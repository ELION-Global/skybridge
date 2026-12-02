# Third-party files: Vallado SGP4 and the AIAA 2006-6753 verification set

The files in this directory are **not** ELION work and are **not** covered by this
repository's Apache-2.0 license. They are redistributed unmodified.

| File | What it is |
|---|---|
| `SGP4.cpp`, `SGP4.h` | SGP4 propagator, C++ version, by David A. Vallado (companion code for *Fundamentals of Astrodynamics and Applications*) |
| `SGP4-VER.TLE` | Official SGP4 verification element sets |
| `tforverf.out` | Official verification output, Fortran implementation |
| `tmatverDec2015.out` | Official verification output, MATLAB implementation |
| `java_sgp4_ver.out` | Official verification output, Java implementation |

## Source and terms

These files accompany:

> D. A. Vallado, P. Crawford, R. Hujsak, T. S. Kelso,
> "Revisiting Spacetrack Report #3," AIAA 2006-6753, AIAA/AAS Astrodynamics Specialist
> Conference, 2006.

Main page: <https://celestrak.org/publications/AIAA/2006-6753/>

From the CelesTrak FAQ (<https://celestrak.org/publications/AIAA/2006-6753/faq.php>):

> "There is no license associated with the code and you may use it for any purpose—personal
> or commercial—as you wish. We ask only that you include citations in your documentation
> and source code to show the source of the code and provide links to the main page, to
> facilitate communications regarding any questions on the theory or source code."

Questions about the SGP4 theory or this code belong with its authors via the main page
above, not with ELION.

## Integrity

SHA-256 of the files exactly as redistributed here (`.gitattributes` keeps Git from
altering their bytes):

```
2ee7ad0e8f201e8251894083fe21e33a7aace2f43c871bf04357eb44a891b06e  SGP4.cpp
2a5ec44e059a52b3173d78d9a28bda8142b4f6497c1eb16febc2cea4b5006b0c  SGP4.h
d246d1d9d768ace445a38a965713fa9ba52d80fd8a41a0502ff83d7acffe2881  SGP4-VER.TLE
cbe6f3ed115de11e0fe0a803910a3f99d41ccf2bb678881836b1cb5fee1efec7  tforverf.out
60dc65d67b6713840f4abbe4203f204016d465ad2d74dde73c1aa622df8414b7  tmatverDec2015.out
c530a31b6244fae9ab0905dd2a1c8961f8ebfa6358ccb95a7d452df60e5ae11f  java_sgp4_ver.out
```
