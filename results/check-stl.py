"""Check STL meshes before slicing.

Usage:
  python check-stl.py <file.stl> [more.stl ...] [--max-size 220x220x250]

Standard library only. Reads binary and ASCII STL. For each file it reports the facet
count, size, volume, and these checks:
  closed     every directed edge has its opposite (no holes, consistent winding)
  manifold   no edge is shared by more than two facets
  outward    the signed volume is positive (normals point out)
  fits       the size fits inside --max-size
With two or more files it also prints the gap between their bounding boxes. STL has no
units; sizes are in file units, which slicers read as millimeters.
Exit code 0 when every file passes, 1 when any check fails, 2 on a read error.
"""

import argparse
import collections
import itertools
import struct
import sys


def read_stl(path):
    with open(path, "rb") as fh:
        data = fh.read()
    if len(data) >= 84:
        count = struct.unpack_from("<I", data, 80)[0]
        if len(data) == 84 + 50 * count:
            tris = []
            for i in range(count):
                v = struct.unpack_from("<12f", data, 84 + 50 * i)
                tris.append((tuple(v[3:6]), tuple(v[6:9]), tuple(v[9:12])))
            return "binary", tris
    text = data.decode("ascii", errors="replace")
    if not text.lstrip().lower().startswith("solid"):
        raise ValueError("not a binary STL (size does not match its facet count) and not ASCII STL")
    verts, tris = [], []
    for line in text.splitlines():
        parts = line.split()
        if parts and parts[0].lower() == "vertex":
            verts.append(tuple(float(p) for p in parts[1:4]))
            if len(verts) == 3:
                tris.append(tuple(verts))
                verts = []
    return "ascii", tris


def key(p):
    return (round(p[0], 5), round(p[1], 5), round(p[2], 5))


def analyse(tris):
    directed = collections.Counter()
    undirected = collections.Counter()
    vol6 = 0.0
    degenerate = 0
    lo = [float("inf")] * 3
    hi = [float("-inf")] * 3
    for a, b, c in tris:
        ka, kb, kc = key(a), key(b), key(c)
        if ka == kb or kb == kc or ka == kc:
            degenerate += 1
        for u, w in ((ka, kb), (kb, kc), (kc, ka)):
            directed[(u, w)] += 1
            undirected[(u, w) if u < w else (w, u)] += 1
        vol6 += (a[0] * (b[1] * c[2] - b[2] * c[1])
                 - a[1] * (b[0] * c[2] - b[2] * c[0])
                 + a[2] * (b[0] * c[1] - b[1] * c[0]))
        for p in (a, b, c):
            for i in range(3):
                lo[i] = min(lo[i], p[i])
                hi[i] = max(hi[i], p[i])
    unpaired = sum(max(0, n - directed.get((w, u), 0)) for (u, w), n in directed.items())
    nonmanifold = sum(1 for n in undirected.values() if n > 2)
    return {
        "facets": len(tris), "unpaired": unpaired, "nonmanifold": nonmanifold,
        "volume": vol6 / 6.0, "degenerate": degenerate, "lo": lo, "hi": hi,
    }


def fmt(v):
    return "%.2f" % v


def main(argv):
    ap = argparse.ArgumentParser(description="Check STL meshes before slicing.")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--max-size", default=None, help="build volume XxYxZ in mm, for example 220x220x250")
    a = ap.parse_args(argv)
    limit = None
    if a.max_size:
        vals = a.max_size.lower().split("x")
        if len(vals) != 3:
            print("check-stl: --max-size must look like 220x220x250")
            return 2
        limit = [float(v) for v in vals]

    failed_any = False
    boxes = []
    for path in a.files:
        try:
            kind, tris = read_stl(path)
        except (OSError, ValueError, struct.error) as err:
            print("check-stl: %s: cannot read: %s" % (path, err))
            return 2
        if not tris:
            print("FAIL %s: no facets" % path)
            failed_any = True
            continue
        r = analyse(tris)
        size = [r["hi"][i] - r["lo"][i] for i in range(3)]
        boxes.append((path, r["lo"], r["hi"]))
        checks = [
            ("closed", r["unpaired"] == 0, "%d unpaired edges" % r["unpaired"]),
            ("manifold", r["nonmanifold"] == 0, "%d edges shared by more than two facets" % r["nonmanifold"]),
            ("outward", r["volume"] > 0, "signed volume %s" % fmt(r["volume"])),
        ]
        if limit:
            fits = all(size[i] <= limit[i] + 1e-6 for i in range(3))
            checks.append(("fits", fits, "%s x %s x %s inside %s" % (
                fmt(size[0]), fmt(size[1]), fmt(size[2]), "x".join(fmt(v).rstrip("0").rstrip(".") for v in limit))))
        failed = [c for c in checks if not c[1]]
        failed_any = failed_any or bool(failed)
        print("%s %s (%s STL)" % ("PASS" if not failed else "FAIL", path, kind))
        print("  facets %d, size %s x %s x %s, volume %s, degenerate facets %d" % (
            r["facets"], fmt(size[0]), fmt(size[1]), fmt(size[2]), fmt(abs(r["volume"])), r["degenerate"]))
        print("  min %s, %s, %s  max %s, %s, %s" % tuple(fmt(v) for v in r["lo"] + r["hi"]))
        for name, ok, text in checks:
            print("  %s %-8s %s" % ("PASS" if ok else "FAIL", name, text))

    for (p1, lo1, hi1), (p2, lo2, hi2) in itertools.combinations(boxes, 2):
        gx = max(lo2[0] - hi1[0], lo1[0] - hi2[0])
        gy = max(lo2[1] - hi1[1], lo1[1] - hi2[1])
        gap = max(gx, gy)
        print("gap %s to %s: %s (bounding boxes%s)" % (
            p1, p2, fmt(gap), ", overlapping in XY" if gap < 0 else ""))
    print("RESULT: %s" % ("FAIL" if failed_any else "PASS"))
    return 1 if failed_any else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
