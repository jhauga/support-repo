# Printed M12 bolt and threaded base for an Ender-3 Pro fit test, FreeCAD 1.1 headless:
#   set _FC_OUT=docs\models
#   freecadcmd docs\models\fastener-test.py
# Units are millimeters. Output: bolt.stl, base.stl (placed on the plate, 10 mm apart).
import math
import os

import FreeCAD as App
import MeshPart
import Part

OUT = os.environ.get("_FC_OUT", ".")

D, P = 12.0, 1.75        # ISO M12 coarse
CLEARANCE = 0.6          # diametral gap: half comes off the bolt, half goes on the hole
THREAD_L = 24.5          # whole turns (14 x 1.75)
HEAD_AF, HEAD_H = 18.0, 8.0
BASE_X, BASE_Y, BASE_Z = 40.0, 40.0, 15.75   # 9 turns
CHAMFER = 1.0
GAP = 10.0               # space between parts on the plate


def threaded_rod(crest_r, pitch, length):
    """Core cylinder plus a 60-degree ridge swept on a helix.
    length should be a whole number of pitches."""
    depth = 5.0 / 8.0 * 0.8660254 * pitch
    r_root = crest_r - depth
    overlap = 0.1
    root_half, crest_half = 0.40 * pitch, pitch / 16.0
    pts = [App.Vector(r_root - overlap, 0, -root_half),
           App.Vector(crest_r, 0, -crest_half),
           App.Vector(crest_r, 0, crest_half),
           App.Vector(r_root - overlap, 0, root_half)]
    ridge = Part.Wire(Part.makeHelix(pitch, length, r_root)).makePipeShell(
        [Part.makePolygon(pts + [pts[0]])], True, True)
    core = Part.makeCylinder(r_root, length + 2 * pitch, App.Vector(0, 0, -pitch))
    rod = core.fuse(ridge, 1e-4).removeSplitter()          # fuzzy fuse
    return rod.common(Part.makeCylinder(crest_r + 1, length))


def bolt(chamfer):
    r = D / 2 - CLEARANCE / 4
    a = HEAD_AF / math.sqrt(3)
    hexagon = [App.Vector(a * math.cos(math.radians(30 + 60 * i)),
                          a * math.sin(math.radians(30 + 60 * i)), 0) for i in range(6)]
    head = Part.Face(Part.makePolygon(hexagon + [hexagon[0]])).extrude(App.Vector(0, 0, HEAD_H))
    shank = threaded_rod(r, P, THREAD_L).translated(App.Vector(0, 0, HEAD_H))
    top = HEAD_H + THREAD_L
    # 45-degree lead-in chamfer at the tip: cut a ring that is a cylinder minus a cone;
    # the cone starts 0.5 outside the crest and ends 0.5 past the tip, so no faces coincide
    z0 = top - chamfer - 0.5
    tip_cone = Part.makeCone(r + 0.5, r - chamfer - 0.5, chamfer + 1.0, App.Vector(0, 0, z0))
    ring = Part.makeCylinder(r + 2, chamfer + 1.0, App.Vector(0, 0, z0)).cut(tip_cone)
    return head.fuse(shank).removeSplitter().cut(ring).removeSplitter()


def base(chamfer):
    r = D / 2 + CLEARANCE / 4
    block = Part.makeBox(BASE_X, BASE_Y, BASE_Z, App.Vector(-BASE_X / 2, -BASE_Y / 2, 0))
    tap = threaded_rod(r, P, BASE_Z + 4 * P).translated(App.Vector(0, 0, -2 * P))
    shape = block.cut(tap)
    # countersink both ends: clears elephant's foot on the bed side and guides the bolt in
    for z0, direction in ((0.0, 1), (BASE_Z, -1)):
        shape = shape.cut(Part.makeCone(r + chamfer, r - 0.5, chamfer + 0.5,
                                        App.Vector(0, 0, z0), App.Vector(0, 0, direction)))
    return shape.removeSplitter()


def one_solid(make, chamfers=(CHAMFER, CHAMFER + 0.05, CHAMFER - 0.05, CHAMFER + 0.1)):
    """A boolean can fail when an edge of the thread meets the chamfer cone exactly, at
    one size only (bolt crest radius 5.85 with a 1.0 chamfer did). Nudge the chamfer."""
    for chamfer in chamfers:
        shape = make(chamfer)
        if shape.isValid() and len(shape.Solids) == 1:
            print(make.__name__, "chamfer", chamfer)
            return shape
    raise RuntimeError("%s: no valid single solid for chamfers %s" % (make.__name__, chamfers))


def export(shape, name):
    mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.02,
                                  AngularDeflection=0.2, Relative=False)
    mesh.write(os.path.join(OUT, name + ".stl"))
    return mesh


# Place for printing: the bolt stands on its head, the base lies flat, GAP apart, both at z = 0.
b = one_solid(bolt).translated(App.Vector(HEAD_AF / 2 + GAP / 2, 0, 0))  # flats face +x and -x
s = one_solid(base).translated(App.Vector(-(BASE_X / 2 + GAP / 2), 0, 0))
doc = App.newDocument("plate")
parts = []
for tag, shp in (("base", s), ("bolt", b)):
    m = export(shp, tag)
    bb = m.BoundBox  # exact; Shape.BoundBox can be loose around swept surfaces
    print(tag, "valid", shp.isValid(), "solids", len(shp.Solids), "facets", m.CountFacets,
          "closed", m.isSolid(), "nonManifold", m.hasNonManifolds(),
          "size %.2f x %.2f x %.2f" % (bb.XLength, bb.YLength, bb.ZLength))
    if not m.isSolid() or m.hasNonManifolds():
        raise RuntimeError(tag + ": mesh is not closed or has non-manifold edges")
    obj = doc.addObject("Mesh::Feature", tag)
    obj.Mesh = m
    parts.append(obj)

