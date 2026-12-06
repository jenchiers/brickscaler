"""
Helper functions for the brick-scale-5x skill (Autodesk Fusion Python API).

These run INSIDE Fusion (sent as a script through the Fusion MCP server), not in
the agent's sandbox. Paste the functions you need above `def run(_context)`.
All public helpers take and return millimetres; Fusion's internal unit is cm.

Every function here was used on real parts (60483, 43093, 32140, 32073).
"""
import math
from collections import defaultdict

import adsk.core
import adsk.fusion

VI = adsk.core.ValueInput
OP = adsk.fusion.FeatureOperations
ED = adsk.fusion.ExtentDirections


# ----------------------------------------------------------------- basics
def P(x, y, z=0.0):
    """Point from mm."""
    return adsk.core.Point3D.create(x / 10.0, y / 10.0, z / 10.0)


def sp(sketch, x, y, z=0.0):
    """Model point (mm) -> sketch-space point (needed for any non-XY plane)."""
    p = sketch.modelToSketchSpace(P(x, y, z))
    return adsk.core.Point3D.create(p.x, p.y, 0)


def z_plane(comp, z_mm, visible=False):
    pi = comp.constructionPlanes.createInput()
    pi.setByOffset(comp.xYConstructionPlane, VI.createByReal(z_mm / 10.0))
    pl = comp.constructionPlanes.add(pi)
    pl.isLightBulbOn = visible
    return pl


def pick_profile(sketch, x, y, z=0.0):
    """Smallest-area profile whose bounding box contains the test point (mm)."""
    pt = sketch.modelToSketchSpace(P(x, y, z))
    best, best_area = None, 1e18
    for i in range(sketch.profiles.count):
        pr = sketch.profiles.item(i)
        bb = pr.boundingBox
        if (bb.minPoint.x - 1e-4 <= pt.x <= bb.maxPoint.x + 1e-4
                and bb.minPoint.y - 1e-4 <= pt.y <= bb.maxPoint.y + 1e-4):
            a = pr.areaProperties().area
            if a < best_area:
                best, best_area = pr, a
    return best


def cut_through(comp, profile, body, height_mm):
    """Symmetric through-cut. NOTE: isFullLength=True -> value is the TOTAL length."""
    ext = comp.features.extrudeFeatures
    ci = ext.createInput(profile, OP.CutFeatureOperation)
    ci.setSymmetricExtent(VI.createByReal(height_mm / 10.0 + 1.0), True)
    ci.participantBodies = [body]
    return ext.add(ci)


def cut_from_plane(comp, profile, body, depth_mm, downward):
    ext = comp.features.extrudeFeatures
    ci = ext.createInput(profile, OP.CutFeatureOperation)
    ci.setOneSideExtent(
        adsk.fusion.DistanceExtentDefinition.create(VI.createByReal(depth_mm / 10.0)),
        ED.NegativeExtentDirection if downward else ED.PositiveExtentDirection)
    ci.participantBodies = [body]
    return ext.add(ci)


def fillet(comp, edges, r_mm):
    fi = comp.features.filletFeatures.createInput()
    fi.edgeSetInputs.addConstantRadiusEdgeSet(edges, VI.createByReal(r_mm / 10.0), False)
    f = comp.features.filletFeatures.add(fi)
    return f.healthState


def vertical_line_edges(body, test_xy_mm):
    """Vertical Line3D edges whose (x, y) in mm satisfies test_xy_mm(x, y)."""
    oc = adsk.core.ObjectCollection.create()
    for e in body.edges:
        if not isinstance(e.geometry, adsk.core.Line3D):
            continue
        a, b = e.startVertex.geometry, e.endVertex.geometry
        if abs(a.x - b.x) < 1e-6 and abs(a.y - b.y) < 1e-6 and test_xy_mm(a.x * 10, a.y * 10):
            oc.add(e)
    return oc


# ------------------------------------------------------ female features
def cross_hole_profile(comp, cx, cy, arm_half=5.0, tip_r=12.0, name="CrossHole"):
    """Axle/cross outline at (cx, cy) on XY: 4 arms of half-width arm_half, tips on tip_r."""
    sk = comp.sketches.add(comp.xYConstructionPlane)
    sk.name = name
    ln, ar = sk.sketchCurves.sketchLines, sk.sketchCurves.sketchArcs
    e = math.sqrt(tip_r * tip_r - arm_half * arm_half)
    h = arm_half
    for k in range(4):
        g = k * math.pi / 2

        def rt(x, y, g=g):
            return P(cx + x * math.cos(g) - y * math.sin(g), cy + x * math.sin(g) + y * math.cos(g))
        ar.addByThreePoints(rt(e, -h), rt(tip_r, 0), rt(e, h))
        ln.addByTwoPoints(rt(e, h), rt(h, h))
        ln.addByTwoPoints(rt(h, h), rt(h, e))
    return pick_profile(sk, cx, cy)


def opening_profile(sketch, cx, cy, ux, uy, z=0.0, rf=1.5, W=13.5, R=18.5, D=20.0):
    """
    Opening between two tubes (radius R, centres at +-D along unit axis (ux,uy) from
    (cx,cy)), walls at +-W across, corner radius rf drawn IN THE SKETCH (prevents
    neighbouring openings from merging). Defaults = 5x values of a thick liftarm.
    """
    vx, vy = -uy, ux
    ln, ar = sketch.sketchCurves.sketchLines, sketch.sketchCurves.sketchArcs

    def q(a, b):
        return sp(sketch, cx + ux * a + vx * b, cy + uy * a + vy * b, z)

    uf = D - math.sqrt((R + rf) ** 2 - (W - rf) ** 2)

    def corner(sa, sb):
        fcx, fcy = sa * uf, sb * (W - rf)
        tcx = sa * D
        dx, dy = fcx - tcx, fcy
        l0 = math.hypot(dx, dy)
        tx, ty = tcx + dx / l0 * R, dy / l0 * R
        wx, wy = fcx, sb * W
        a1 = math.atan2(wy - fcy, wx - fcx)
        a2 = math.atan2(ty - fcy, tx - fcx)
        da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        am = a1 + da / 2
        ar.addByThreePoints(q(wx, wy), q(fcx + rf * math.cos(am), fcy + rf * math.sin(am)), q(tx, ty))
        return (wx, wy), (tx, ty)

    w1, t1 = corner(1, 1)
    w2, t2 = corner(1, -1)
    w3, t3 = corner(-1, -1)
    w4, t4 = corner(-1, 1)
    ln.addByTwoPoints(q(*w4), q(*w1))
    ln.addByTwoPoints(q(*w2), q(*w3))
    ar.addByThreePoints(q(*t1), q(D - R, 0), q(*t2))
    ar.addByThreePoints(q(*t3), q(-(D - R), 0), q(*t4))
    return pick_profile(sketch, cx, cy, z)


# --------------------------------------------------------- male features
def axle_square_end(comp, w, rt, half_len, end_sections, cx=0.0, name="Axle"):
    """
    Plain axle along Z centred at (cx, 0): straight cross between +-end_sections[0][0],
    lofted ends through end_sections = [(z, centre_tip_r, edge_tip_x), ...] (mm, z>0,
    last section usually xc == xe -> straight arm end). Sharp inner corners.
    """
    ext = comp.features.extrudeFeatures

    def section(z, xc, xe, nm):
        pl = z_plane(comp, z)
        sk = comp.sketches.add(pl)
        sk.name = nm
        ln, ar = sk.sketchCurves.sketchLines, sk.sketchCurves.sketchArcs
        for k in range(4):
            g = k * math.pi / 2

            def r(x, y, g=g):
                return sp(sk, cx + x * math.cos(g) - y * math.sin(g), x * math.sin(g) + y * math.cos(g), z)
            if xc - xe > 1e-3:
                ar.addByThreePoints(r(xe, -w), r(xc, 0), r(xe, w))
            else:
                ln.addByTwoPoints(r(xe, -w), r(xe, w))
            ln.addByTwoPoints(r(xe, w), r(w, w))
            ln.addByTwoPoints(r(w, w), r(w, xe))
        best, ba = None, 1e18
        for i in range(sk.profiles.count):
            a = sk.profiles.item(i).areaProperties().area
            if a < ba:
                best, ba = sk.profiles.item(i), a
        return best

    z0 = end_sections[0][0]
    mid = section(-z0, end_sections[0][1], end_sections[0][2], name + "_mid")
    ci = ext.createInput(mid, OP.NewBodyFeatureOperation)
    ci.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VI.createByReal(2 * z0 / 10.0)),
                        ED.PositiveExtentDirection)
    body = ext.add(ci).bodies.item(0)
    body.name = name
    for sgn in (1, -1):
        li = comp.features.loftFeatures.createInput(OP.JoinFeatureOperation)
        for i, (z, xc, xe) in enumerate(end_sections):
            li.loftSections.add(section(sgn * z, xc, xe, "%s_end%+d_%d" % (name, sgn, i)))
        li.isSolid = True
        li.participantBodies = [body]
        comp.features.loftFeatures.add(li)
    return body


def fillet_axle_concave(comp, axle_body, w_mm, cx=0.0, r_mm=2.0):
    """Fillet the concave cross corners (|x|=|y| at start, end and midpoint)."""
    oc = adsk.core.ObjectCollection.create()
    c = cx / 10.0
    for e in axle_body.edges:
        a, b = e.startVertex.geometry, e.endVertex.geometry
        ok, s0, s1 = e.evaluator.getParameterExtents()
        ok, m = e.evaluator.getPointAtParameter((s0 + s1) / 2)
        if all(abs(abs(p.x - c) - abs(p.y)) < 1e-4 and abs(p.x - c) < (w_mm + 0.1) / 10 and p.z > -1e-6
               for p in (a, b, m)) and abs(a.x - c) > 1e-4:
            oc.add(e)
    return oc.count, fillet(comp, oc, r_mm)


# ------------------------------------------------------------ verification
def mesh_vertices_x5(mesh_body):
    c = mesh_body.displayMesh.nodeCoordinatesAsDouble
    return sorted(set((round(c[i] * 50, 4), round(c[i + 1] * 50, 4), round(c[i + 2] * 50, 4))
                      for i in range(0, len(c), 3)))


def vertex_deviation(app, body, verts_mm):
    """Distances (mm) from mesh vertices x5 to the solid."""
    mm = app.measureManager
    return [mm.measureMinimumDistance(P(*v), body).value * 10 for v in verts_mm]


def mesh_shells(mesh_body):
    """(number of shells, number of open/non-manifold edges)."""
    dm = mesh_body.displayMesh
    c, idx = dm.nodeCoordinatesAsDouble, dm.nodeIndices

    def key(k):
        return (round(c[3 * k], 5), round(c[3 * k + 1], 5), round(c[3 * k + 2], 5))
    par = {}

    def f(a):
        while par.setdefault(a, a) != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    ec = defaultdict(int)
    for t in range(0, len(idx), 3):
        ks = [key(idx[t + j]) for j in range(3)]
        for k in ks[1:]:
            par[f(ks[0])] = f(k)
        for a, b in ((0, 1), (1, 2), (2, 0)):
            ec[tuple(sorted((ks[a], ks[b])))] += 1
    shells = set(f(key(idx[t])) for t in range(0, len(idx), 3))
    return len(shells), sum(1 for v in ec.values() if v != 2)


def edge_probe(body, origin_mm, direction, t0, t1, iters=40):
    """Bisection along origin + t*direction (mm) for the solid/void transition."""
    out = adsk.fusion.PointContainment.PointOutsidePointContainment

    def solid(t):
        return body.pointContainment(P(origin_mm[0] + t * direction[0],
                                       origin_mm[1] + t * direction[1],
                                       origin_mm[2] + t * direction[2])) != out
    s0 = solid(t0)
    for _ in range(iters):
        tm = (t0 + t1) / 2
        if solid(tm) == s0:
            t0 = tm
        else:
            t1 = tm
    return (t0 + t1) / 2


# ----------------------------------------------------------------- export
def export_step(app, body, path, rotations=()):
    """
    Export one body to STEP via a temporary document.
    rotations: sequence of (angle_deg, (ax, ay, az), (ox, oy, oz) in mm), applied in order.
    Returns (ok, solids_in_file, is_mm).
    """
    src = app.activeDocument
    tb = adsk.fusion.TemporaryBRepManager.get()
    t = tb.copy(body)
    for ang, axis, origin in rotations:
        m = adsk.core.Matrix3D.create()
        m.setToRotation(math.radians(ang), adsk.core.Vector3D.create(*axis), P(*origin))
        tb.transform(t, m)
    doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    d = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
    d.designType = adsk.fusion.DesignTypes.DirectDesignType
    d.rootComponent.bRepBodies.add(t)
    ok = d.exportManager.execute(d.exportManager.createSTEPExportOptions(path, d.rootComponent))
    doc.close(False)
    src.activate()
    txt = open(path, errors="ignore").read()
    return ok, txt.count("MANIFOLD_SOLID_BREP"), ".MILLI.,.METRE." in txt
