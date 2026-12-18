"""Check a sliced G-code file before anyone prints it.

Usage:
  python check-gcode.py <file.gcode> [--bed 220x220] [--max-z 250]
                        [--nozzle 180-215] [--bed-temp 50-65] [--parts 2]

Standard library only. Prints ASCII. Exit code 0 when every check passes, 1 when any
check fails, 2 on a usage error. It reads the file; it never sends anything to a printer.
"""

import argparse
import collections
import re
import sys

FORBIDDEN = {
    "M500": "save settings to EEPROM",
    "M502": "factory reset",
    "M303": "PID autotune",
    "M92": "set steps per mm",
    "M206": "set home offsets",
    "M428": "set home offsets here",
    "M851": "set probe offset",
    "M997": "firmware update",
    "M112": "emergency stop",
    "SAVE_CONFIG": "Klipper save config",
}
LIMITS = ("M201", "M203", "M204", "M205")
EPS = 1e-3
WORD = re.compile(r"([A-Z])\s*([-+]?(?:\d+\.?\d*|\.\d+))")


def parse_range(text, name):
    m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)\s*", text)
    if not m:
        raise SystemExit("check-gcode: %s must look like 180-215" % name)
    return float(m.group(1)), float(m.group(2))


def parse_size(text, name, parts):
    vals = text.lower().split("x")
    if len(vals) != parts:
        raise SystemExit("check-gcode: %s must look like %s" % (name, "x".join(["220"] * parts)))
    return [float(v) for v in vals]


def fmt(v):
    return ("%.2f" % v).rstrip("0").rstrip(".")


def islands(segments, cell=1.0, min_size=5.0):
    """Connected groups of extrusion on one layer: rasterize each segment to cells of
    `cell` mm and join touching cells (8 neighbours). Returns the size of each group that
    is at least min_size mm across."""
    cells = set()
    for x0, y0, x1, y1 in segments:
        n = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) / (cell / 2)) + 1)
        for i in range(n + 1):
            t = i / n
            cells.add((int((x0 + (x1 - x0) * t) // cell), int((y0 + (y1 - y0) * t) // cell)))
    seen, sizes = set(), []
    for start in cells:
        if start in seen:
            continue
        seen.add(start)
        stack, xs, ys = [start], [], []
        while stack:
            cx, cy = stack.pop()
            xs.append(cx)
            ys.append(cy)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    nb = (cx + dx, cy + dy)
                    if nb in cells and nb not in seen:
                        seen.add(nb)
                        stack.append(nb)
        size = max(max(xs) - min(xs), max(ys) - min(ys)) * cell + cell
        if size >= min_size:
            sizes.append(size)
    return sorted(sizes, reverse=True)


def main(argv):
    ap = argparse.ArgumentParser(description="Check a G-code file before printing.")
    ap.add_argument("gcode")
    ap.add_argument("--bed", default="220x220", help="bed size in mm, XxY")
    ap.add_argument("--max-z", type=float, default=250.0, help="build height in mm")
    ap.add_argument("--nozzle", default="180-215", help="allowed nozzle range in C")
    ap.add_argument("--bed-temp", default="50-65", help="allowed bed range in C")
    ap.add_argument("--parts", type=int, default=1, help="number of parts expected")
    a = ap.parse_args(argv)
    bed_x, bed_y = parse_size(a.bed, "--bed", 2)
    noz_lo, noz_hi = parse_range(a.nozzle, "--nozzle")
    bed_lo, bed_hi = parse_range(a.bed_temp, "--bed-temp")

    try:
        with open(a.gcode, "r", encoding="utf-8", errors="replace") as fh:
            lines = fh.read().splitlines()
    except OSError as err:
        print("check-gcode: cannot read %s: %s" % (a.gcode, err))
        return 2

    pos = {"X": None, "Y": None, "Z": None}   # physical position, None until known
    offset = {"X": 0.0, "Y": 0.0, "Z": 0.0}   # physical minus logical (G92)
    abs_xyz, abs_e, e_mode_cmd = True, True, None
    e_pos = 0.0
    net_e = 0.0
    first_extrude = None
    home_line = None
    heat_wait = None            # (line, value) of an in-range M109 before extrusion
    out_of_bounds = []
    xy_min = [float("inf"), float("inf")]
    xy_max = [float("-inf"), float("-inf")]
    z_max_all = float("-inf")
    z_max_print = float("-inf")
    temps = {"nozzle": [], "bed": []}
    bad_temps = []
    forbidden = []
    limits = 0
    arcs = 0
    labels = collections.OrderedDict()
    layers = collections.defaultdict(list)    # z -> extruding XY segments
    info = {}

    for no, raw in enumerate(lines, 1):
        stripped = raw.strip()
        if stripped.startswith(";"):
            c = stripped[1:].strip()
            m = re.match(r"printing object (.+?)(?: id:\d+)?(?: copy \d+)?$", c)
            if m and not c.startswith("stop"):
                labels.setdefault(m.group(1).strip(), no)
            m = re.match(r"MESH:(.+)$", c)
            if m and m.group(1).strip() != "NONMESH":
                labels.setdefault(m.group(1).strip(), no)
            for key, pat in (("slicer", r"generated (?:by|with) (.+?)(?: on \d{4}-.*)?$"),
                             ("slicer", r"Generated with (.+)$"),
                             ("flavor", r"gcode_flavor = (.+)$"),
                             ("flavor", r"FLAVOR:(.+)$"),
                             ("time", r"estimated printing time \(normal mode\) = (.+)$"),
                             ("time", r"TIME:(\d+)$"),
                             ("time", r"total estimated time: (.+)$"),
                             ("filament", r"filament used \[mm\] = (.+)$"),
                             ("filament", r"Filament used: (.+)$"),
                             ("printer_profile", r"printer_settings_id = (.*)$"),
                             ("print_profile", r"print_settings_id = (.*)$"),
                             ("filament_profile", r"filament_settings_id = (.*)$")):
                m2 = re.match(pat, c)
                if m2 and key not in info and m2.group(1).strip() not in ("", '""'):
                    info[key] = m2.group(1).strip()
            continue
        code = stripped.split(";", 1)[0].strip()
        if not code:
            continue
        upper = code.upper()
        head = upper.split()[0]
        if head.startswith("EXCLUDE_OBJECT_DEFINE"):
            m = re.search(r"NAME=(\S+)", code, re.I)
            if m:
                labels.setdefault(m.group(1), no)
            continue
        if head == "M486":
            m = re.search(r"A\"?([^\"]+)\"?", code[4:])
            if m:
                labels.setdefault(m.group(1).strip(), no)
            continue
        cmd = re.match(r"([GM])0*(\d+)", head)
        cmd = (cmd.group(1) + cmd.group(2)) if cmd else head
        words = {k: float(v) for k, v in WORD.findall(upper[len(head):])}

        if cmd in FORBIDDEN:
            forbidden.append((no, cmd))
            continue
        if cmd in LIMITS:
            limits += 1
        if cmd in ("G2", "G3"):
            arcs += 1
        if cmd == "G90":   # Marlin: G90 and G91 set E too; a later M82 or M83 overrides
            abs_xyz = True
            abs_e = True
        elif cmd == "G91":
            abs_xyz = False
            abs_e = False
        elif cmd == "M82":
            abs_e, e_mode_cmd = True, "M82"
        elif cmd == "M83":
            abs_e, e_mode_cmd = False, "M83"
        elif cmd == "G92":
            for ax in "XYZ":
                if ax in words and pos[ax] is not None:
                    offset[ax] = pos[ax] - words[ax]
            if "E" in words:
                e_pos = words["E"]
        elif cmd == "G28":
            axes = [ax for ax in "XYZ" if re.search(r"\b" + ax, upper[len(head):])] or list("XYZ")
            for ax in axes:
                pos[ax] = 0.0
                offset[ax] = 0.0
            if home_line is None:
                home_line = no
        elif cmd in ("M104", "M109", "M140", "M190"):
            val = words.get("S", words.get("R"))
            if val is None:
                bad_temps.append((no, cmd, "no S or R value"))
                continue
            kind = "nozzle" if cmd in ("M104", "M109") else "bed"
            lo, hi = (noz_lo, noz_hi) if kind == "nozzle" else (bed_lo, bed_hi)
            temps[kind].append(val)
            if val != 0 and not (lo - EPS <= val <= hi + EPS):
                bad_temps.append((no, cmd, "%s C is outside %s-%s" % (fmt(val), fmt(lo), fmt(hi))))
            if cmd == "M109" and val != 0 and lo - EPS <= val <= hi + EPS and first_extrude is None and heat_wait is None:
                heat_wait = (no, val)
        elif cmd in ("G0", "G1", "G2", "G3"):
            prev_x, prev_y = pos["X"], pos["Y"]
            for ax in "XYZ":
                if ax in words:
                    if abs_xyz:
                        pos[ax] = words[ax] + offset[ax]
                    elif pos[ax] is not None:
                        pos[ax] = pos[ax] + words[ax]
            extruding = False
            if "E" in words:
                delta = (words["E"] - e_pos) if abs_e else words["E"]
                e_pos = words["E"] if abs_e else e_pos + words["E"]
                net_e += delta
                extruding = delta > EPS
            for i, ax in enumerate("XY"):
                if pos[ax] is not None:
                    xy_min[i] = min(xy_min[i], pos[ax])
                    xy_max[i] = max(xy_max[i], pos[ax])
                    limit = bed_x if ax == "X" else bed_y
                    if pos[ax] < -EPS or pos[ax] > limit + EPS:
                        out_of_bounds.append((no, "%s%s outside 0-%s" % (ax, fmt(pos[ax]), fmt(limit))))
            if pos["Z"] is not None:
                z_max_all = max(z_max_all, pos["Z"])
                if pos["Z"] > a.max_z + EPS:
                    out_of_bounds.append((no, "Z%s above %s" % (fmt(pos["Z"]), fmt(a.max_z))))
            if extruding:
                if first_extrude is None:
                    first_extrude = no
                if pos["Z"] is not None:
                    z_max_print = max(z_max_print, pos["Z"])
                    if None not in (prev_x, prev_y, pos["X"], pos["Y"]):
                        layers[round(pos["Z"], 3)].append((prev_x, prev_y, pos["X"], pos["Y"]))

    results = []

    def check(name, ok, text):
        results.append((name, ok, text))

    if first_extrude is None:
        check("home", False, "no extruding move found")
    elif home_line is None or home_line > first_extrude:
        check("home", False, "no G28 before the first extrusion (line %d)" % first_extrude)
    else:
        check("home", True, "G28 at line %d comes before the first extrusion at line %d" % (home_line, first_extrude))

    if first_extrude is None:
        check("heat", False, "no extruding move found")
    elif heat_wait is None:
        check("heat", False, "no M109 to %s-%s C before the first extrusion (line %d): the nozzle may be cold"
              % (fmt(noz_lo), fmt(noz_hi), first_extrude))
    else:
        check("heat", True, "M109 S%s at line %d waits for the nozzle before the first extrusion"
              % (fmt(heat_wait[1]), heat_wait[0]))

    if out_of_bounds:
        shown = "; ".join("line %d %s" % ob for ob in out_of_bounds[:3])
        check("bounds", False, "%d move%s off the bed or too high: %s" % (len(out_of_bounds), "" if len(out_of_bounds) == 1 else "s", shown))
    else:
        rng = "X %s-%s, Y %s-%s" % (fmt(xy_min[0]), fmt(xy_max[0]), fmt(xy_min[1]), fmt(xy_max[1])) \
            if xy_min[0] != float("inf") else "no XY moves"
        check("bounds", True, "%s, Z max %s (bed %sx%s, max Z %s)"
              % (rng, fmt(z_max_all) if z_max_all != float("-inf") else "n/a", fmt(bed_x), fmt(bed_y), fmt(a.max_z)))

    if bad_temps:
        check("temps", False, "; ".join("line %d %s %s" % t for t in bad_temps[:4]))
    else:
        nz = sorted(set(temps["nozzle"]))
        bd = sorted(set(temps["bed"]))
        check("temps", True, "nozzle %s (%s-%s); bed %s (%s-%s)" % (
            ", ".join(fmt(v) for v in nz) or "none", fmt(noz_lo), fmt(noz_hi),
            ", ".join(fmt(v) for v in bd) or "none", fmt(bed_lo), fmt(bed_hi)))

    if forbidden:
        check("commands", False, "; ".join("line %d %s (%s)" % (n, c, FORBIDDEN[c]) for n, c in forbidden[:4]))
    else:
        check("commands", True, "no firmware-changing or stop commands")

    if e_mode_cmd is None:
        check("extrusion", False, "extrusion mode not stated (no M82 or M83)")
    elif net_e <= 0:
        check("extrusion", False, "%s set, but net extrusion is %s mm" % (e_mode_cmd, fmt(net_e)))
    else:
        check("extrusion", True, "%s (%s); net extrusion %s mm" % (
            e_mode_cmd, "absolute" if e_mode_cmd == "M82" else "relative", fmt(net_e)))

    zs = sorted(layers)
    counts = []
    for z in zs[1:11]:
        counts.append(len(islands(layers[z])))
    island_count = 0
    if counts:
        tally = collections.Counter(counts)
        top = max(tally.values())
        island_count = max(c for c, n in tally.items() if n == top)
    if labels:
        names = list(labels)
        check("parts", len(names) >= a.parts, "%d labeled objects: %s (need %d)"
              % (len(names), ", ".join(names[:6]), a.parts))
    else:
        check("parts", island_count >= a.parts,
              "no object labels; %d separate island%s of extrusion at least 5 mm across "
              "(most common count over printing layers 2 to %d: %s) (need %d)"
              % (island_count, "" if island_count == 1 else "s", len(counts) + 1, " ".join(str(c) for c in counts) or "none", a.parts))

    print("check-gcode: %s" % a.gcode)
    for name, ok, text in results:
        print("%s %-9s %s" % ("PASS" if ok else "FAIL", name, text))
    print("info layers %d (Z levels with extrusion), print height %s mm, highest move %s mm"
          % (len(zs), fmt(z_max_print) if z_max_print != float("-inf") else "n/a",
             fmt(z_max_all) if z_max_all != float("-inf") else "n/a"))
    print("info slicer %s; flavor %s; time %s; filament %s"
          % (info.get("slicer", "not stated"), info.get("flavor", "not stated"),
             info.get("time", "not stated"), info.get("filament", "not stated")))
    profiles = ", ".join("%s %s" % (k.replace("_", " "), info[k])
                         for k in ("printer_profile", "print_profile", "filament_profile") if k in info)
    print("info profiles %s" % (profiles or "not named in the file"))
    print("info arcs (G2/G3) %d; machine limit commands (M201-M205) %d" % (arcs, limits))
    failed = [n for n, ok, _ in results if not ok]
    print("RESULT: %s (%d of %d checks passed)" % ("PASS" if not failed else "FAIL " + ", ".join(failed),
                                                     len(results) - len(failed), len(results)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
