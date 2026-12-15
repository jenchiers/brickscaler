---
name: brick-scale-5x
description: Rebuild a LEGO®-compatible part mesh in Autodesk Fusion at exactly 500% as smooth true-curve solids with tested print fits and print-friendly adaptations (a 3D-print model project based on LEGO, not a replica), verify, export STEP and output print settings.
---

# Brick part → 5× printable solid (Autodesk Fusion)

Turns a brick-part mesh (OBJ/STL, e.g. a Mecabricks or Studio export) that the user has imported into an open Autodesk Fusion design into a smooth, printable solid at **exactly 5× scale**, with **tested fit corrections** on connection features, verifies it against the mesh, saves, exports a STEP, and ends with a **standard print-settings block**.

Works through the Autodesk Fusion MCP connector (local Fusion MCP server). If no Fusion tools are available, see *Troubleshooting*.

**Project goal – a big 3D-printed model based on LEGO®, not a big LEGO set.** The parts must fit each other and look right in the model. Where an exact copy of the brick geometry prints badly or fits badly, we change it: **we do what needs doing to make it print and fit** (§1 rule 7, §5.4.1). What never changes is listed in rule 7.

---

## 0. Start of every run (in this order)

1. **Part ID.** Every run is tied to a part ID (the official design number, e.g. `60483`). Take it from the user's message, the Fusion document name, or the mesh body name (`60483.obj` → `60483`). If none of these is a plausible part ID, **ask for it before doing anything else** – the ID is the key for the part registry, the export file name and all feedback.
2. **Registry lookup.** Look the ID up in §4 (and in `parts/<ID>.md` if that folder exists next to this file). Its status decides how confident the output is (§4.1).
3. **Print profile.** The fit table and print settings are tuned for one setup (§7). If the user's printer, nozzle or material clearly differs, say so once and flag all fits as *untested for this setup*. If a `profiles/` folder exists next to this file, use the matching profile from it.
4. **Inspect Fusion** (read-only) and go through the workflow (§5). Do the whole flow without stopping, except where this skill says to ask.

---

## 1. Hard rules

1. **Exactly 5×.** Mesh point p → solid point 5·p, about the world origin. Never any other factor, never "fit" anything by scaling. Small scale errors add up across a large build.
2. **Round, not faceted – the reason this skill exists.** Scaling a mesh (in Fusion, a slicer or anywhere) enlarges every facet. Never scale the mesh and never use mesh-to-BRep conversion (Prismatic etc.) as the result. Rebuild every feature as true B-rep geometry (lines, arcs, circles, cylinders, revolves, lofts, splines, fillets) from measured mesh dimensions × 5. Every curved surface in the result must be an analytic or smooth NURBS surface. If a feature cannot be built as true geometry, stop and ask – never fall back to facets.
3. **Complete – every hole, slot, opening, rib, notch, ridge, round-over and chamfer.** Inventory *all* mesh vertices, not just the obvious holes. Do not build until the unexplained-vertex list is empty; do not report done until verification proves nothing is missing. A missed feature means a reprint later.
4. **Female exact, male corrected – on every part.** Female features (pin holes, counterbores, axle/cross holes, sockets) stay exactly 5×. Only male connection features (pins, axles, collars, ribs, lips, studs…) get fit corrections (§6). A part with both kinds gets both treatments. This keeps every printed female part reusable when fits are retuned.
5. **Save** the Fusion document after every change, without asking.
6. Fusion API length unit is **cm** (mm × 0.1).
7. **Print first – change the geometry where printing needs it.** This is a 3D-print project based on LEGO, not a replica.
   - **Never changes:** the 5× scale and the 8 mm × 5 = 40 mm pitch, every female hole (exact), part lengths, and the outer shape you see once the model is assembled.
   - **May change:** male fits (§6) and any shape change that is **hidden once assembled** (inside a hole, under a collar, on a face against the bed) – e.g. the flats and square-cut tips on lying axles (§5.4.1).
   - **Visible changes** only when there is no hidden option, and only after asking.
   - **Always report** every change from the brick geometry: in the inventory (§5.3), the final report (`Print adaptations` line, §5.8) and the part record (§9). A change must still be true geometry (rule 2) and verified (§5.5).

---

## 2. Part classes (decide one per part – it drives fits, orientation and profile)

| Class | Examples | Fits | Print profile (§7) |
|---|---|---|---|
| **F – female structural** | beams/liftarms (straight, bent, L), connectors/blocks with holes along one axis | none (exact) | F |
| **F2 – female, holes in several axes** | perpendicular connectors, blocks with side holes | none (exact) | F, *orientation untested* – see §8 |
| **M1 – male with collar** | axle-pin, friction pin with collar/stop | pin + axle rows | M1 |
| **M2 – plain axle** | axles of any length without collar | axle rows | M2 |
| **M3 – pin without axle** | 2L/3L friction pins with centre collar | pin rows | M1-like, *untested* |
| **X – unknown connection type** | studs/anti-studs, gears, ball joints, clips, hinges | **none known** | ask – §8 |

A part's class + registry status determine the confidence line in the final report.

---

## 3. Lessons learned (do not repeat these mistakes)

- Mesh dimensions are **not** fit-ready: pin/hole are line-to-line (pins broke when forced), axles had 0.1 mm (×1) slack (fell out). Always apply §6.
- Mesh axles differ per part (arms 1.8 vs 2.0, tips Ø4.7 vs Ø4.8, rounded vs sharp inner corners). Fits are **final targets relative to the exact hole**, never offsets from the mesh.
- An opening between holes was missed once because only the regions around holes were measured. Classify every vertex.
- Neighbouring openings cut with sharp corners can overlap and merge (lost wall at the inner corner of an L-beam). Draw opening corner fillets **in the sketch**.
- A naive fillet edge filter caught arcs whose endpoints share x. Always filter by geometry type (Line3D vs Arc3D) **and** position.
- `setSymmetricExtent(d, True)` means **total** length d (an axle came out ±7 instead of ±11.75).
- Mesh files can be several open, overlapping shells (inside/outside tests fail) – check shells before using a volume test.
- Print-side lessons are in §7.5.
- Overhang check: for a downward face with outward unit normal n (n.z < 0), the angle between the face and the bed is **acos(−n.z)**. ≥ 45° prints without support. (Once reported as 90 − acos(−n.z) – that formula is wrong.) When in doubt, use the slicer's overhang preview.
- A fit that works upright does **not** carry over to a lying print: the lying 32073 axle needed arm half-width 4.975, not the upright-tested 5.05 (§6).

---

## 4. Part registry

### 4.1 Status levels
- **tested** – printed and assembled with the profile in §7; fits confirmed.
- **derived** – geometry verified, uses only connection types that are tested on another part; not printed itself yet.
- **untested** – new class, new connection type, or new print orientation. Say "**this part has not been printed with this skill before**" and offer a test coupon (§8).

### 4.2 Known parts (×1 dimensions; ×5 in brackets)
| ID | Name | Class | Status | Notes |
|---|---|---|---|---|
| 60483 | Liftarm thick 1×2, pin hole + axle hole | F | tested | Reference female block. Axle hole: arms 2.0, Ø4.8, corners r0.6, r0.4 round-over top+bottom; 2.0 slot from axle hole into a through-opening between the holes (walls ±2.7, corners r0.3); pin hole Ø4.8 + counterbores Ø6.2×0.76 both sides; 7.4×15.4×7.92. |
| 43093 | Axle 1L with pin, friction ridges | M1 | tested | Axle 38.75 (×5) with rounded tip; collar Ø6.2×0.8; pin Ø4.8, bore Ø3.2, slot 1.0 with r0.5 end and flared mouth, snap lip, 4 ramp ribs at 45°, 3 collar ribs at 60/180/300°. Mesh = 12 open shells (no volume test). |
| 32140 | Liftarm thick L 2×4 | F | derived | 1 axle hole (r0.3 round-over top only, bottom sharp) + 4 pin holes with counterbores; 1 through-opening + 3 blind openings with a 2.0 web at mid-height; r0.3 round-over on all outer top/bottom edges; inner L corner r0.3. Large footprint → warping risk (§7.2). |
| 32073 | Axle 5 | M2 | tested (full 197 mm axle printed lying on X1C; fit from X2D coupons) | Arms 2.0 / tips Ø4.8 in mesh (line-to-line), sharp inner corners; ends go from round tip to square arm end over the last 0.96 → lofted ends. 197 mm long at 5×. Printed lying with print adaptations (§5.4.1): arm half-width 4.975, tip r 11.80, 1.0 mm flats, lower two tips cut square. |

Add a row for every part processed (§9). If `parts/<ID>.md` exists, it holds the detailed record and print history.

---

## 5. Workflow

### 5.1 Inspect (read-only)
Active document name, open documents, design type, timeline, user parameters, mesh bodies (name, triangle count, bbox in mm), B-rep bodies. A Part Design allows one component → build all bodies in the root component. Work in the active document; if the user means another open document, read it via `app.documents` without activating unless needed.

### 5.2 Measure – thoroughly
- Unique vertices rounded to 0.001 mm. Levels along x, y and z; bbox.
- Per candidate hole axis: radii per z-level and xy points sorted by angle.
- Check **all three axes** for holes (side holes are common).
- Classify every vertex (outline, holes, counterbores, openings, ribs…). Print the **unexplained** list and keep going until it is empty. Dump triangles in unexplained regions to tell walls from flat-face triangulation points (coplanar extra vertices on a flat face are not features).
- Round-overs vs chamfers: vertices at e.g. top−0.088 / top−0.3 with matching inset ⇒ fillet r0.3; check top and bottom separately (they can differ).
- Openings: test inside/outside on the mesh at several z to find through vs blind and web thickness.
- Shell check: count connected shells and open edges (decides which verification is valid).
- Screenshots of the mesh from at least 4 directions incl. bottom.
- Count features per type for verification.

### 5.3 Write the inventory
One compact list to the user: each feature ×1 → ×5, plus class and which fits apply. Then build directly, unless the part is class X / has an unknown connection type (→ §8, ask first).

### 5.4 Build
- One feature group per script call; print `healthState` and face counts.
- Profiles: pick by bounding-box containment of a test point, smallest area.
- Through cuts: `setSymmetricExtent(H + margin, True)` (= total length).
- Blind openings: cut from top and from bottom planes to the web.
- **Opening corner fillets in the sketch** (lines + tangent arcs); vertical hole-corner fillets and round-overs as fillet features, edges selected by type **and** position.
- **Axle (with curved-side tip, e.g. 43093):** two slabs (XZ and YZ profile, sides with the measured tip curve), join, intersect with a revolved tip (fitted spline through measured points), fillet the concave edges (|x|≈|y| at start, end and midpoint).
- **Axle (square-end tip, e.g. 32073):** straight cross extrusion + smooth **loft** through the measured end cross-sections (tip arcs → straight arm end), joined both ends.
- **Ribs/lip:** revolve the lip; ribs = arc-section prism ∩ ramp-profile prism, rotated with MoveFeature, joined.
- Male features: read fit values from user parameters (§6), always targeting the final dimensions relative to the exact hole.
- If a build goes wrong in a way that is hard to patch, delete the timeline back to the mesh and rebuild cleanly.

#### 5.4.1 Print adaptations (rule 7)
Build the part true to the mesh first, then apply the adaptations on a copy for the export (keep the clean body in the Fusion design). Tested so far:

**M2 – lying axle** (32073; arms in an X, axis along Y):
1. **Fits for lying axles** (§6): arm half-width **4.975**, tip radius **11.80**.
2. **Square-cut the two lower arms** (the arms that point down after rotation) at e = √(RT² − w²) from the axis – where the tip rounding starts. Their rounded tips are flatter than 45° near the bed (drooping, layer shifts, rough lower legs). After the cut every downward face is ≥ 45°. e is also the furthest a square end can reach: its corners then sit on the tip circle, so it still fits the hole. Upper two arms keep their full rounded tips and do the radial centring.
3. **Flats on the bed:** cut 1.0 mm off above the lowest edges (plane at z = −(e + w)/√2 + 1.0 after rotation). Gives two ~2 mm wide contact strips instead of two sharp edges (sharp edges came off the bed).
4. Rotate as §5.7, then translate so the flats sit at z = 0.

All of this sits inside the hole once assembled; only the flats show on exposed axle stretches. Verify arm half-width on all 4 arms, tip reach per arm, 1 lump, flat areas, and report it.

### 5.5 Verify (report the numbers)
- **Female/unchanged geometry:** distance from every mesh vertex ×5 to the solid (`measureManager.measureMinimumDistance`). Pass: max < 0.05 mm (facet noise up to ~0.15 mm at small blends is acceptable – explain it).
- **Volume test** (only if the mesh is one closed shell): ray-parity inside/outside on a grid (~1.7–1.9 mm) vs `pointContainment`; mismatches with a mesh neighbour within 0.8 mm that agrees are boundary noise. Pass: 0 real mismatches.
- **Male parts:** vertex distances are 0 for enlarged regions, so measure real dimensions by bisection along rays with `pointContainment` (arm half-width on all arms at several heights, tip r, pin body r, collar r, each rib/lip peak) and report fit vs exact hole. All must match §6 within 0.01 mm.
- **Completeness:** feature counts match the inventory; bbox along every axis = mesh bbox ×5 (except where a male fit applies).
- **Roundness:** list face geometry types – curved regions must be Cylinder/Cone/Torus/NURBS, not many small planes.
- Timeline healthy; iso screenshots top and bottom.

### 5.6 Save
`document / save` – no asking.

### 5.7 Export STEP
- STEP of one body only works via a temporary document: `TemporaryBRepManager.copy(body)` → (rotate, below) → `documents.add(FusionDesignDocumentType)` → `DirectDesignType` → `rootComponent.bRepBodies.add(copy)` → `exportManager.createSTEPExportOptions(path, rootComponent)` → execute → `doc.close(False)` → reactivate source doc. (`createSTEPExportOptions(body)` and `TemporaryBRepManager.exportToFile('.step')` fail.)
- Check: one `MANIFOLD_SOLID_BREP` per body, units `.MILLI.,.METRE.`.
- **File name = part ID**: `~/Downloads/<ID>.step` (strip version suffixes like ` v3` from the document name). Existing file = re-export of the same part: overwrite and say so. Test coupons: `<ID> test.step`.
- **Export orientation** (rotation; geometry changes only via §5.4.1, never scale) so the slicer's *Seam = Back* puts the Z-seam in a non-contact zone (§7.3), and – for classes printed lying down – already in print orientation:
  - F / F2: rotate about Z so the open arm of an axle hole (the arm running into a slot/opening) faces +Y; otherwise an inner corner of the cross hole.
  - M1: inner corner of the axle cross at +Y (arms at ±45°); keep collar ribs off +Y. If ribs and cross corners share angles, prioritise the cross and tell the user which loop to seam-paint.
  - M2: lying, axis along **Y** (front–back), arms in an **X** (45°), with the §5.4.1 adaptations (square lower tips + flats) – without them the rounded lower tips are flatter than 45° near the bed; seam Back lands on the rear end face.
  - Verify the rotation with a `pointContainment` probe and report it.

### 5.8 Final report – always this structure
```
PART <ID> – <name>   class <F/F2/M1/M2/M3/X>   status <tested/derived/untested>
File: ~/Downloads/<ID>.step (new/overwritten) – exported rotated <angle>, <zone> faces +Y
Fusion document saved: <name>
Geometry: max vertex deviation <x> mm · volume test <n> samples / <m> mismatches (or "n/a: open mesh") · curved faces: <types>
Fits (male only): <feature>: <±value> per side (target <±value>) …
Print adaptations: <every change from the brick geometry and why, or "none"> (§5.4.1)
PRINT SETTINGS – profile <F / M1 / M2> (<setup>)
  Orientation   …
  Layer height  … (first layer …)
  Walls/infill  …
  Supports      …
  Bed adhesion  brim … · elephant-foot compensation … · bed …°C · plate prep …
  Seam          Back (part is pre-rotated) · auto-arrange: rotation OFF
  Temperatures  nozzle … · cooling …
  Assembly      by hand, never hammer
Confidence: <tested on this part / derived from <IDs> / NOT printed before → test coupon offer>
```
Fill every line from §7; never improvise settings that contradict it. For *derived* and *untested* parts end with the feedback questions from §8.3.

---

## 6. Fit table – targets relative to the EXACT 5× hole

Setup: PETG, 0.4 mm nozzle, Bambu Lab printer, profiles §7. Per side; + = clearance, − = interference.

| Feature | Target (×5) | Fit | Status |
|---|---|---|---|
| Axle arm half-width – upright (M1) | **5.05** (hole 5.00) | −0.05 | tested (stubs: 0 too loose, −0.10 very tight; −0.05 chosen because long axles through several holes and paint add friction) |
| Axle tip radius – upright (M1) | **11.90** (hole 12.00) | +0.10 | tested |
| Axle arm half-width – lying (M2) | **4.975** (hole 5.00) | +0.025 | tested on 32073 coupons, PETG dried: 5.05 had to be hammered in, 4.90 way too loose, 4.975 perfect by hand (5.025 and 5.00 in the same batch were tighter) |
| Axle tip radius – lying (M2) | **11.80** (hole 12.00) | +0.20 | tested with the arm row above (upper tips only; lower tips cut square, §5.4.1) |
| Pin body radius | **11.80** (hole 12.00) | +0.20 | tested (snug by hand) |
| Collar radius | **15.30** (counterbore 15.50) | +0.20 | tested |
| Collar friction rib peak | **12.20** | −0.20 | tested |
| Ramp rib peak (on flex slot) | **12.30** | −0.30 | tested |
| Snap lip peak | **12.40** | −0.40 | tested (snaps into far counterbore) |

- Store as user parameters in each design: `scale=5`, `fit_axle_arm=0.55 mm`, `fit_axle_tip=0.15 mm`, `fit_pin_body=-0.2 mm`, `fit_collar=-0.2 mm`, `int_collar_rib=0.2 mm`, `int_ramp_rib=0.3 mm`, `int_lip=0.4 mm`. (Axle values are relative to a 4.5 / 11.75 base: target = 4.5 + fit_axle_arm and 11.75 + fit_axle_tip.)
- Keep the mesh's own shape for everything else on male parts (inner-corner fillets or sharp corners, tip shape, slot, ribs' positions and lengths), except the print adaptations in §5.4.1.
- Use the fit row for the print orientation – upright and lying axles need different values.
- Lengths are never changed by fits.
- Values are only valid with the §7 profiles. Another printer/material/nozzle = untested: offer a coupon (§8) before printing many parts.

---

## 7. Print profiles

### 7.1 Base (every part)
| Setting | Value | Status |
|---|---|---|
| Material / nozzle | PETG, 0.4 mm | tested |
| Nozzle temperature | 245–250 °C | tested |
| Part cooling | ~20–30 % (layer adhesion) | tested |
| Bed temperature | **80 °C** (70 °C default warped large parts and left first-layer lines visible) | recommended, being confirmed |
| Plate prep | wash with dish soap + warm water, don't touch; smooth PEI → glue stick as release agent; textured PEI → none | recommended |
| First layer | 0.20 mm, bed levelling on at print start; if lines still visible: Z-offset −0.02 or first-layer flow +5 % | recommended |
| Seam | **Back** – parts are exported pre-rotated; turn **rotation off** in auto-arrange; check the seam in the preview | tested (seam on a contact face made one insertion angle tight) |
| Assembly | by hand; if it needs force, the fit or the print is wrong – never hammer | tested (a forced pin broke) |
| No pauses | **a pause at any layer ruins the part's strength there**: the layer cools, the next one barely bonds, and the part snaps cleanly at that layer. Avoid anything that makes the printer wait mid-print (filament swaps that can stall, runout, manual pause). Check the print log or time estimate for a pause; if there was one, don't trust the part – reprint | tested (18651: two prints that paused at a support-filament swap – once for hours, once shorter per the log – snapped by hand at that layer; the next print, without a pause and with a filled bore top, was very strong) |

### 7.2 Profile F – female parts
| Setting | Value |
|---|---|
| Orientation | holes vertical (as exported) |
| Layer height | **0.20 mm** |
| Walls | 4–5 around holes |
| Supports | none (only openings and holes along Z) |
| Brim | **brim ears** on parts longer than ~100 mm or with corners (L/T shapes); otherwise none |
| Elephant-foot compensation | default (0.15) |

### 7.3 Profile M1 – male with collar (axle-pins, pins with collar)
| Setting | Value |
|---|---|
| Orientation | **upright, axle UP, pin end on the plate** – never axle tip-down (the rounded tip becomes an overhang and leaves a ridge that jams) |
| Layer height | **0.16 mm** (first layer 0.20). Deliberately ≠ 0.20 of female parts: equal pitch makes ridges nest and grind; 4:5 slides smoothly. Never 0.10 (2:1 still nests) |
| Walls/infill | solid: 8–9 walls or 100 % (no thin shell at the slot root) |
| Supports | tree supports **only under the collar**. With a separate support filament: support **base in the part filament (PETG)**, support filament **only for the interface** – fewer swaps, so fewer chances to stall (§7.1 No pauses; recommended, not yet tested) |
| Elephant-foot compensation | default |
| Horizontal printing | **don't**: a PLA support interface under PETG has zero adhesion (part lifted off); PETG supports or split-and-glue add too much post-processing |

### 7.4 Profile M2 – plain axles (no collar)
Requires the §5.4.1 adaptations in the export (flats + square lower tips). Tested on 30 mm coupons of 32073 (PETG, 0.4, Bambu Lab X2D) and the full 197 mm axle (Bambu Lab X1C).

| Setting | Value | Status |
|---|---|---|
| Material | PETG **dried** (65 °C, 8 h+) – wet PETG left the lower arms rough even with good geometry | tested |
| Orientation | **lying, axis front–back (Y), arms in an X (45°)** as exported: both ends vertical, layers along the axle (strong in bending/torsion) | tested |
| Layer height | 0.16 mm, first layer 0.20 mm at 20–30 mm/s | tested |
| Walls/infill | 100 % | tested |
| Supports | none needed with the §5.4.1 shape | tested |
| Bed adhesion | **outer brim 8–10 mm, brim-object gap 0**; bed 80 °C; clean plate | tested |
| Temperatures | nozzle ~240 °C; part fan off for the first 2–3 layers, then 40–50 %; overhang fan 80–90 % | tested |
| Speed | outer walls 50–60 mm/s, slow down for overhangs on | tested |
| Travel | avoid crossing walls; Z-hop ~0.4 mm | tested |
| Chamber | heating off, door slightly open (PETG) | tested |
| Seam | Back (lands on the rear end face) | tested |
| Elephant-foot compensation | **0–0.05** (contact is two thin strips; 0.15 erases the first layer) | recommended |
| Check | layer-1 preview: two continuous strips along the full length, joined to the brim; overhang preview: nothing red on the lower arms | |
| Why not upright | tall thin column wobbles, bottom tip would print tip-down, and an upright axle snaps at a layer line in bending | |

### 7.5 Print-side lessons
- Grinding/snagging when inserting → equal layer pitch on male and female; use 0.16 vs 0.20.
- One insertion angle tight, others loose → seam on a contact face; seam Back + pre-rotated export.
- Ridge ~5 mm from an axle end → that end printed tip-down.
- Slot half snapped at a layer line → too much interference + hammering; fits in §6 + solid infill fixed it.
- Corner lifting / layer-shift-like step, visible lines on the bottom → bed too cold / plate not clean / first layer too high (§7.1).
- Lying axle came off the bed → it stood on two sharp edges; 1.0 mm flats + outer brim gap 0 fixed it (§5.4.1).
- Lying axle: line ~3 mm up where the lower legs merge, drooping and layer shifts on the two lower legs only (upper legs fine), even after drying → rounded lower tips are flatter than 45° near the bed; square-cutting them fixed it (§5.4.1).
- Lying axle too tight with the upright fit (5.05 had to be hammered in) → lying axles have their own fit row (§6).
- Part snapped cleanly at one layer, very easily, while the rest is strong → the printer paused at that layer (e.g. stuck on a filament swap); the cold layer barely bonded. Look for the pause in the log and reprint (§7.1 No pauses).

---

## 8. Unknown or untested parts – educated guess, cheap test, feedback

### 8.1 Educated guess
For a part not in the registry: classify it by geometry (§2) and compare its connection features with the reference dimensions (pin hole Ø4.8 + counterbore Ø6.2×0.76, axle hole 2.0/Ø4.8, axle 1.8–2.0/Ø4.7–4.8, pitch 8, beam width 7.4, height 7.92). If every connection feature matches a tested one, the part is **derived**: use the tested fits/profile and say which part it is derived from. Otherwise it is **untested**.

Always say it plainly: **"This part has not been printed with this skill before."** – for untested parts, and for derived parts with a new size, footprint (> ~100 mm) or orientation.

### 8.2 Offer a test coupon – less waste
Ask: *"Do you want a test coupon first?"* Make the smallest print that tests only the unknown:
- **Female feature / new hole type:** a thin slice of the part (≈10 mm at 5×) containing the feature, cut with planes in Fusion (Split Body), exported as `<ID> test.step`.
- **Male feature:** a stub = collar (or a thin base) + ~20 mm of the feature with the real tip; **3 variants on one plate** (e.g. fit 0 / −0.05 / −0.10), marked with 1/2/3 notches in the base. Once one variant is too tight and another too loose, test the gap in **0.025 mm steps**.
- **Lying axle:** 30 mm pieces with the §5.4.1 shape, notches cut into an upper arm tip (hidden in the hole when pushed in fully – remove the brim first).
- **New orientation (e.g. lying axles):** a short segment (one module, 40 mm at 5×) in the exact print orientation.
- **Long or large parts:** test the coupon first, never the full part.
- Test against an already printed reference female part (e.g. 60483) instead of printing a new mate.

### 8.3 Ask for feedback (end of every derived/untested report, and after a coupon)
1. Does it go in by hand? Too loose / snug / too tight / not at all?
2. Same at every insertion angle and from both ends?
3. Any print defect (warping, layer shift, ridge, seam bump, elephant foot, broken layer)? Where?
4. Settings actually used (layer height, orientation, supports, brim, bed temp) if different from the report.
5. For coupons with variants: which notch number fits best?

Close with: *"Say **done** when the part is printed and fits – I'll then record it in the repository with a pull request (§9.1)."*

### 8.4 Record the result (§9)

---

## 9. Learning loop – how the skill grows

After feedback, or when the user marks a part as **done**, write a **part record** in this exact format and show it to the user:
```
PART RECORD <ID> – <name>
class: <…>   status: <tested/derived/untested>   date: <YYYY-MM-DD>
setup: <material, nozzle, printer, profile>
geometry notes (×1): <features, anything unusual>
fits used: <feature: value …>
print adaptations: <changes from the brick geometry, or none>
result: <fit description per connection, defects>
changes: <fit or profile changes decided, with reason>
```
Then:
1. **Update this skill** – propose an update that adds/updates the row in §4.2 (and §6/§7 if a value or setting changed, with the reason in the Status column). Keep the tables; never delete history silently.
2. **Shared repository** – part marked done → pull request (§9.1). Not done yet → no pull request; offer a "Print report" issue if the result is useful to others.
3. Change a locked value in §6/§7 only after a test print confirms it, and say which test.

### 9.1 Part marked done → pull request
Repository: `jenchiers/brickscaler`; skill folder in it: `plugins/brick-scale/skills/brick-scale-5x/`.

**When:** the user says a part is done ("done", "it fits", "mark 32073 as done"). A failed print, a planned retry or a finished export is **not** done: keep the result for the print history and wait.

1. **Result known?** If the fit, defects or settings used were not given, ask §8.3 first. Never invent a result.
2. **Status.** `tested` only if the full part was printed and assembled. If only a coupon worked, keep the current status and record the coupon.
3. **Compare with the latest `main`** (fresh clone, not the installed copy) and with open pull requests:
   - no `parts/<ID>.md` → **new part**: create it from `parts/_template.md` and add the §4.2 row;
   - file exists and the status, result or settings are new → update the file and row, and **add** a print-history line (include failed attempts; never remove old lines);
   - nothing new → say so, no pull request;
   - open pull request for this part → update that one if you can push to it; otherwise link it and ask.
4. **Permission.** If the user's GitHub account can push to the repository, "done" is the go-ahead. Otherwise show the record and ask once before forking: the pull request is public, under their account.
5. **Branch and files.** Branch `part-<ID>` (in a fork without push access). Change only `parts/<ID>.md`, the §4.2 row and the patch version in `plugins/brick-scale/.claude-plugin/plugin.json`. Fit, profile or print-adaptation changes (§5.4.1/§6/§7) normally go in a separate pull request with their test print; if the maintainer asks for one pull request, put both in it, bump the minor version and say so in the description. Edit the repository's files; never copy an installed SKILL.md over them (it may be renamed or outdated).
6. **Check the diff:** no model files (OBJ/STL/STEP/3MF/F3D/G-code), no personal data (names, local paths), and a GitHub `noreply` address as commit email.
7. **Open the pull request** with `.github/pull_request_template.md` filled in: what was printed, settings, result. Tick only what is true. Give the user the link. **Never merge it** – the maintainer reviews.
8. **No GitHub access** (no `gh`, not signed in, no connector) → give the finished `parts/<ID>.md` and the §4.2 row, and say that no pull request was opened.

---

## 10. Fusion API recipes and pitfalls
If `scripts/fusion_helpers.py` exists next to this file, reuse its functions (paste them into the Fusion script) instead of rewriting them.
- Script entry point `def run(_context: str)`, don't catch exceptions (errors must surface). Use `readOnly: true` for inspection scripts.
- Mesh vertices: `meshBody.displayMesh.nodeCoordinatesAsDouble` (cm) and `nodeIndices` for triangles.
- Shells/open edges: union-find on rounded vertex keys; edge count ≠ 2 ⇒ open/non-manifold.
- Sketch points on non-XY planes: always convert with `sketch.modelToSketchSpace(point)`.
- Profile choice: smallest-area profile whose bounding box contains a test point.
- Opening outline between two tubes of radius R at ±D with walls at ±W and corner radius rf: fillet centre u = D − √((R+rf)² − (W−rf)²), v = ±(W−rf); tangent point on the tube along the line tube-centre → fillet-centre at distance R.
- Edge selection for fillets: test `isinstance(edge.geometry, adsk.core.Line3D/Arc3D)`, endpoints and midpoint (`edge.evaluator.getPointAtParameter`).
- Dimension probe: bisection along a ray with `body.pointContainment(point) != PointOutsidePointContainment`, 40 iterations.
- Revolve around the Z axis: `comp.zConstructionAxis`; around another axis: a construction line in the sketch.
- Delete back to the mesh: iterate the timeline from the end and `entity.deleteMe()` (index 0 = mesh base feature).
- Rotation for export: `Matrix3D.setToRotation(angle, axisVector, origin)` + `TemporaryBRepManager.transform(body, matrix)`.
- Print adaptations on a temporary copy: `TemporaryBRepManager.createBox(OrientedBoundingBox3D…)` + `booleanOperation(target, box, Difference/Intersection)` for cuts and flats; add the result to a temporary direct-design document for the export.
- Scripts that open documents: wrap in `try/finally`, close only the documents the script opened (`doc.close(False)`) and reactivate the user's document – never close or save the user's other documents.
- `face.evaluator.parametricRange()` returns a `BoundingBox2D` (use `.minPoint/.maxPoint`), not a tuple.

## 11. Troubleshooting
- **Fusion tools missing / "server unavailable" / calls time out:** Fusion must run with *Preferences → General → API → Fusion MCP Server* enabled (local endpoint, default port 27182). A timeout usually means Fusion is hung or busy (dialogs, many open documents): save, restart Fusion, restart the Claude app. Test: an MCP `initialize` POST to `http://127.0.0.1:27182/mcp` must return JSON.
- **A script fails mid-way:** read the error, inspect the timeline health, fix or delete back and rebuild – never leave half-built geometry unreported.
- **Print defects:** §7.5.

*LEGO® is a trademark of the LEGO Group, which does not sponsor, authorize or endorse this skill.*
