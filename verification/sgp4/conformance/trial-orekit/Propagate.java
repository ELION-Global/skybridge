
import java.nio.file.*;
import java.util.*;
import org.hipparchus.geometry.euclidean.threed.Vector3D;
import org.orekit.data.DataContext;
import org.orekit.frames.*;
import org.orekit.propagation.analytical.tle.*;
import org.orekit.time.*;
import org.orekit.utils.*;

public class Propagate {
    public static void main(String[] args) throws Exception {
        // Orekit needs leap seconds; the published ones up to 2017 cover every epoch in the set.
        DataContext.getDefault();
        List<OffsetModel> leaps = new ArrayList<>();
        int[][] table = {{1972,1,10},{1972,7,11},{1973,1,12},{1974,1,13},{1975,1,14},{1976,1,15},{1977,1,16},{1978,1,17},{1979,1,18},{1980,1,19},{1981,7,20},{1982,7,21},{1983,7,22},{1985,7,23},{1988,1,24},{1990,1,25},{1991,1,26},{1992,7,27},{1993,7,28},{1994,7,29},{1996,1,30},{1997,7,31},{1999,1,32},{2006,1,33},{2009,1,34},{2012,7,35},{2015,7,36},{2017,1,37}};
        for (int[] row : table) leaps.add(new OffsetModel(new DateComponents(row[0], row[1], 1), row[2]));
        TimeScalesFactory.addUTCTAIOffsetsLoader(() -> leaps);
        TimeScale utc = TimeScalesFactory.getUTC();
        Frame frame = FramesFactory.getEME2000(); // SGP4 output frame label only; no transform is applied
        List<String> lines = new ArrayList<>();
        for (String line : Files.readAllLines(Path.of(args[0]), java.nio.charset.StandardCharsets.ISO_8859_1))
            if (!line.isBlank() && !line.startsWith("#")) lines.add(line);
        StringBuilder out = new StringBuilder();
        for (int i = 0; i + 1 < lines.size(); i += 2) {
            String one = lines.get(i), two = lines.get(i + 1);
            String[] span = two.substring(69).trim().split("\\s+");
            double start = Double.parseDouble(span[0]), stop = Double.parseDouble(span[1]), step = Double.parseDouble(span[2]);
            out.append(one, 2, 7).append(" xx\n");
            double t = 0;
            try {
                TLE tle = new TLE(one.substring(0, 69), two.substring(0, 69), utc);
                TLEPropagator p = TLEPropagator.selectExtrapolator(tle, frame);
                boolean first = true;
                double next = Math.abs(start) > 1e-8 ? start - step : start;
                while (true) {
                    PVCoordinates pv = p.getPVCoordinates(tle.getDate().shiftedBy(t * 60));
                    Vector3D r = pv.getPosition(), v = pv.getVelocity();
                    out.append(String.format(Locale.ROOT, " %16.8f %16.8f %16.8f %16.8f %12.9f %12.9f %12.9f%n", t, r.getX()/1000, r.getY()/1000, r.getZ()/1000, v.getX()/1000, v.getY()/1000, v.getZ()/1000));
                    if (next >= stop) break;
                    next = Math.min(next + step, stop);
                    t = next;
                }
            } catch (Exception e) {
                System.err.println(one.substring(2, 7) + " t=" + t + " " + e.getClass().getSimpleName() + ": " + e.getMessage());
                out.append(String.format(Locale.ROOT, "# *** error: t:= %f *** code = -1%n", t));
            }
        }
        Files.writeString(Path.of(args[1]), out);
    }
}
