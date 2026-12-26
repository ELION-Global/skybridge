use std::fmt::Write;
fn main() {
    let args: Vec<String> = std::env::args().collect();
    let bytes = std::fs::read(&args[1]).unwrap();
    let text: String = bytes.iter().map(|b| *b as char).collect();
    let lines: Vec<&str> = text.lines().map(|l| l.trim_end()).filter(|l| !l.trim().is_empty() && !l.starts_with('#')).collect();
    let mut out = String::new();
    for pair in lines.chunks(2) {
        let (one, two) = (pair[0], pair[1]);
        writeln!(out, "{} xx", &one[2..7]).unwrap();
        let span: Vec<f64> = two[69..].split_whitespace().map(|x| x.parse().unwrap()).collect();
        let elements = match sgp4::Elements::from_tle(None, one[..69].as_bytes(), two[..69].as_bytes()) {
            Ok(e) => e,
            Err(e) => { println!("{} parse: {e}", &one[2..7]); writeln!(out, "# *** error: t:= 0.0 *** code = -1").unwrap(); continue; }
        };
        let constants = match sgp4::Constants::from_elements_afspc_compatibility_mode(&elements) {
            Ok(c) => c,
            Err(e) => { println!("{} init: {e}", &one[2..7]); writeln!(out, "# *** error: t:= 0.0 *** code = -1").unwrap(); continue; }
        };
        let mut step = |t: f64| -> bool {
            match constants.propagate_afspc_compatibility_mode(sgp4::MinutesSinceEpoch(t)) {
                Ok(p) => { writeln!(out, "{:17.8} {:17.8} {:17.8} {:17.8} {:12.9} {:12.9} {:12.9}", t, p.position[0], p.position[1], p.position[2], p.velocity[0], p.velocity[1], p.velocity[2]).unwrap(); true }
                Err(e) => { println!("{} t={t}: {e}", &one[2..7]); writeln!(out, "# *** error: t:= {t} *** code = -1").unwrap(); false }
            }
        };
        if !step(0.0) { continue; }
        let mut t = if span[0].abs() > 1e-8 { span[0] - span[2] } else { span[0] };
        while t < span[1] {
            t = (t + span[2]).min(span[1]);
            if !step(t) { break; }
        }
    }
    std::fs::write(&args[2], out).unwrap();
}
