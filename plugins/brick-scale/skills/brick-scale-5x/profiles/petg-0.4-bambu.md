---
profile: petg-0.4-bambu
material: PETG
nozzle: 0.4
printer: Bambu Lab (Bambu Studio)
status: tested (base, F, M1); M2 in test
---

# PETG · 0.4 mm · Bambu Lab

This is the reference profile; SKILL.md §6–§7 mirror it.

## Fits (per side, relative to the exact 5× hole)
| Feature | Target ×5 | Fit | Status |
|---|---|---|---|
| Axle arm half-width | 5.05 | −0.05 | tested |
| Axle tip radius | 11.90 | +0.10 | tested |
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

## F – female
0.20 mm layers · holes vertical · 4–5 walls · no supports · brim ears on parts > ~100 mm or with corners · elephant-foot compensation default (0.15).

## M1 – male with collar
0.16 mm layers (first 0.20) · upright, axle up, pin end down · solid (8–9 walls or 100 %) · tree supports under the collar only · never horizontal on a PLA interface.

## M2 – plain axle (in test)
0.16 mm · lying along Y, arms in an X (45°) · no supports · brim gap 0 or brim ears · bed 80 °C · elephant-foot compensation 0–0.05 · solid.
