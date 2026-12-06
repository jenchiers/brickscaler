# Part registry

One file per part, named `<ID>.md` (the official design number). The skill reads `parts/<ID>.md` when it exists; the summary row lives in SKILL.md §4.2.

## Status levels
- **tested** – printed and assembled with a listed profile; fits confirmed.
- **derived** – geometry verified; only uses connection types tested on another part; not printed itself.
- **untested** – new class, connection type, size or orientation.

## Template
Copy `_template.md`, fill it in, and open a pull request (or use the "Print report" issue form).
Never commit meshes or exported STEP files – only measurements and results.
