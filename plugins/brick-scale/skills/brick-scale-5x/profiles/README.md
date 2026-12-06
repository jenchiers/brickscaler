# Print profiles

One file per **material + nozzle + printer family**, e.g. `petg-0.4-bambu.md`, `pla-0.4-prusa.md`, `abs-0.6-voron.md`.

Fits depend on the setup, so every profile carries its own fit table (targets relative to the exact 5× hole) next to the slicer settings. The skill uses the profile that matches the user's setup; if none matches it uses `petg-0.4-bambu.md` and flags everything as *untested for this setup*.

A new profile starts as a copy of an existing one with every value marked `untested`, and becomes `tested` value by value through coupons (SKILL.md §8) and print reports.
