---
profile: petg-0.4-bambu
material: PETG
nozzle: 0.4
printer: Bambu Lab (Bambu Studio)
status: tested (base, F, M1); M2 tested (32073, X2D + X1C)
---

# PETG · 0.4 mm · Bambu Lab

This is the reference profile; SKILL.md §6–§7 mirror it.

## Fits (per side, relative to the exact 5× hole)
| Feature | Target ×5 | Fit | Status |
|---|---|---|---|
| Axle arm half-width – upright (M1) | 5.05 | −0.05 | tested |
| Axle tip radius – upright (M1) | 11.90 | +0.10 | tested |
| Axle arm half-width – lying (M2) | 4.975 | +0.025 | tested (32073 coupons) |
| Axle tip radius – lying (M2) | 11.80 | +0.20 | tested (32073 coupons) |
| Pin body radius | 11.80 | +0.20 | tested |
| Collar radius | 15.30 | +0.20 | tested |
| Collar rib peak | 12.20 | −0.20 | tested |
| Ramp rib peak | 12.30 | −0.30 | tested |
| Snap lip peak | 12.40 | −0.40 | tested |

## Base
| Setting | Value | Status |
|---|---|---|
| Nozzle | 245–250 °C | tested |
| Part cooling | 20–30 % | tested |
| Bed | 80 °C | being confirmed (70 °C warped large parts) |
| Plate | soap + water; smooth PEI → glue stick; textured PEI → none | recommended |
| First layer | 0.20 mm, bed levelling on | recommended |
| Seam | Back, auto-arrange rotation off | tested |
| No pauses | a pause at a layer (stalled filament swap, runout, manual pause) leaves a weak layer that snaps cleanly – check the log, reprint if it paused | tested (18651) |

## F – female
0.20 mm layers · holes vertical · 4–5 walls · no supports · brim ears on parts > ~100 mm or with corners · elephant-foot compensation default (0.15).

## M1 – male with collar
0.16 mm layers (first 0.20) · upright, axle up, pin end down · solid (8–9 walls or 100 %) · tree supports under the collar only (support base in PETG, support filament only for the interface) · never horizontal on a PLA interface.

## M2 – plain axle (tested)
Needs the print adaptations of SKILL.md §5.4.1 (1.0 mm flats, lower two tips cut square).
PETG dried 65 °C 8 h+ · 0.16 mm (first 0.20 at 20–30 mm/s) · lying along Y, arms in an X (45°) · 100 % · no supports · outer brim 8–10 mm, gap 0 · bed 80 °C · nozzle ~240 °C · fan off first 2–3 layers, then 40–50 %, overhang fan 80–90 % · outer walls 50–60 mm/s, slow down for overhangs · avoid crossing walls, Z-hop 0.4 · chamber heating off, door ajar · elephant-foot compensation 0–0.05.
