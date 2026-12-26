/* sgp4ver.cpp - SpectrumGuard verification driver for Vallado's SGP4.
 *
 * The official TestSGP4.cpp is MSVC-only (_tmain, fopen_s, scanf_s), so this is a
 * portable replacement. It calls the vendored SGP4Funcs with no modification and
 * reproduces the official driver's loop exactly:
 *
 *   - twoline2rv with typerun 'v' (start/stop/step appended to line 2 of the TLE)
 *   - WGS-72 gravity; opsmode 'a' (AFSPC, as TestSGP4.cpp hardcodes at line 325) unless
 *     'improved' is asked for. The official reference files do not all use the same mode.
 *   - one call at tsince = 0 printed first, then step from startmfe to stopmfe
 *
 * One deliberate difference: when a case already fails at tsince = 0 (satellite 33334), this
 * prints the error. The official driver prints whatever the previous satellite left behind.
 *
 * Output matches the reference .out layout: tsince, r[3] km, v[3] km/s, then the
 * osculating elements from rv2coe.
 *
 *   sgp4ver <tle-file> <out-file> [afspc|improved]
 */
#include "SGP4.h"
#include <stdio.h>
#include <string.h>
#include <math.h>

static const double PI  = 3.14159265358979323846;
static const double RAD = 180.0 / PI;

int main(int argc, char **argv)
{
    const char *inname  = (argc > 1) ? argv[1] : "vendor/SGP4-VER.TLE";
    const char *outname = (argc > 2) ? argv[2] : "out/tcppver.out";

    const char *modename = (argc > 3) ? argv[3] : "afspc";
    if (strcmp(modename, "afspc") != 0 && strcmp(modename, "improved") != 0) {
        fprintf(stderr, "mode must be afspc or improved, not %s\n", modename);
        return 1;
    }

    FILE *infile = fopen(inname, "r");
    if (!infile) { fprintf(stderr, "cannot open %s\n", inname); return 1; }
    FILE *outfile = fopen(outname, "w");
    if (!outfile) { fprintf(stderr, "cannot open %s\n", outname); return 1; }

    const char typerun = 'v', typeinput = 'e';
    const char opsmode = (modename[0] == 'i') ? 'i' : 'a';
    const gravconsttype whichconst = wgs72;

    char longstr1[130], longstr2[130];
    elsetrec satrec;
    double ro[3], vo[3], startmfe, stopmfe, deltamin, tsince;
    double p, a, ecc, incl, node, argp, nu, m, arglat, truelon, lonper;
    int nsat = 0;

    for (;;) {
        /* skip comment lines, as the official driver does */
        int got = 0;
        while (fgets(longstr1, 130, infile)) {
            if (longstr1[0] != '#') { got = 1; break; }
        }
        if (!got || !fgets(longstr2, 130, infile)) break;

        satrec.classification = 'U';
        strncpy(satrec.intldesg, "          ", 11);
        satrec.ephtype = 0; satrec.elnum = 0; satrec.revnum = 0;

        SGP4Funcs::twoline2rv(longstr1, longstr2, typerun, typeinput, opsmode,
                              whichconst, startmfe, stopmfe, deltamin, satrec);
        fprintf(outfile, "%s xx\n", satrec.satnum);
        nsat++;

        SGP4Funcs::sgp4(satrec, 0.0, ro, vo);
        if (satrec.error > 0) {
            fprintf(outfile, "# *** error: t:= %f *** code = %3d\n", 0.0, satrec.error);
            continue;
        }
        fprintf(outfile, " %16.8f %16.8f %16.8f %16.8f %12.9f %12.9f %12.9f\n",
                satrec.t, ro[0], ro[1], ro[2], vo[0], vo[1], vo[2]);

        tsince = startmfe;
        if (fabs(tsince) > 1.0e-8) tsince -= deltamin;   /* don't emit t=0 twice */

        while ((tsince < stopmfe) && (satrec.error == 0)) {
            tsince += deltamin;
            if (tsince > stopmfe) tsince = stopmfe;

            SGP4Funcs::sgp4(satrec, tsince, ro, vo);

            if (satrec.error > 0) {
                /* the verification set deliberately includes decayed/bad cases */
                fprintf(outfile, "# *** error: t:= %f *** code = %3d\n",
                        satrec.t, satrec.error);
                break;
            }
            fprintf(outfile, " %16.8f %16.8f %16.8f %16.8f %12.9f %12.9f %12.9f",
                    tsince, ro[0], ro[1], ro[2], vo[0], vo[1], vo[2]);
            SGP4Funcs::rv2coe_SGP4(ro, vo, satrec.mus, p, a, ecc, incl, node, argp,
                                   nu, m, arglat, truelon, lonper);
            fprintf(outfile, " %14.6f %8.6f %10.5f %10.5f %10.5f %10.5f %10.5f\n",
                    a, ecc, incl * RAD, node * RAD, argp * RAD, nu * RAD, m * RAD);
        }
    }
    fclose(infile); fclose(outfile);
    fprintf(stderr, "propagated %d satellites -> %s\n", nsat, outname);
    return 0;
}
