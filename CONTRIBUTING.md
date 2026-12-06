# Contributing to brickscaler

Thanks for helping! Full background is in the [README](README.md#contributing). The maintainer reviews and merges pull requests; everything else (tags, releases, the upload ZIP) is automated.

## Ways to contribute
| You have… | Do this | Git needed? |
|---|---|---|
| Printed a part and know how it fitted | **Issue → Print report** (paste the PART RECORD block from the skill) | no |
| A part that was rebuilt wrongly, or a part you'd like added | **Issue → Part request / question** | no |
| A finished registry entry | Pull request with `parts/<ID>.md` + SKILL.md §4.2 row | yes |
| A dialled-in setup (other material/nozzle/printer) | Pull request with `profiles/<material>-<nozzle>-<printer>.md` | yes |
| A better fit value or rule | Pull request with the test print described | yes |

## Pull request steps
1. Fork, create a branch (`part-32140`, `profile-pla-0.4-prusa`, …).
2. Make the change:
   - part: copy `plugins/brick-scale/skills/brick-scale-5x/parts/_template.md` → `parts/<ID>.md`, fill it in, and add/update the row in SKILL.md §4.2;
   - profile: copy `profiles/petg-0.4-bambu.md`, rename, mark everything `untested`, promote only tested values.
3. Raise `version` in `plugins/brick-scale/.claude-plugin/plugin.json`:
   - patch (1.0.0 → 1.0.1): parts, docs
   - minor (1.0.x → 1.1.0): profiles, fit values, workflow rules
   - major (→ 2.0.0): changes that break existing usage
4. Open the pull request and tick the checklist.

After the merge the release workflow publishes `v<version>` with a new `brick-scale-5x.zip` automatically.

## Rules
- **No model files** – no OBJ, STL, STEP, 3MF, F3D or G-code (blocked by `.gitignore`). Measurements, notes and photos only.
- **Honest status** – `tested` only when that part was printed and assembled; `derived` when it only reuses tested connection types; otherwise `untested`.
- **Evidence for fits** – fit values and print settings change only with a described test print.
- **Female exact, male corrected** – never add clearance to holes; fits go on male features.
- **Keep SKILL.md compact** (under ~500 lines) – details go into `parts/` and `profiles/`.
- **No personal data** in any file.

## Let Claude help
With the skill installed, say *"32073 is done"* once the part is printed and fits. With GitHub access Claude opens the pull request (it asks first if you can't push to this repository); otherwise it gives you the parts file and SKILL.md row.
