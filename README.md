# brickscaler

**Turn a brick-part mesh into a smooth, print-ready solid at exactly 500 % – with fits that actually work.**

brickscaler is an [Agent Skill](https://agentskills.io) for Claude. Claude drives Autodesk Fusion for you: it measures a part mesh, rebuilds every feature as real CAD geometry at exactly 5× scale, applies print-tested fit corrections to pins and axles, checks the result against the original, exports a STEP file and tells you exactly how to print it.

**It's a 3D-print project based on LEGO, not a LEGO replica:** scale, pitch, holes and lengths stay exact, but where the brick shape prints or fits badly, brickscaler changes it – hidden where possible, and always reported.

> LEGO® is a trademark of the LEGO Group, which does not sponsor, authorize or endorse this project. See [Legal](#legal).

---

## Contents

1. [Why this exists](#why-this-exists)
2. [What you get](#what-you-get)
3. [How it works – the short version](#how-it-works--the-short-version)
4. [Requirements](#requirements)
5. [Setup step 1 – Enable the MCP server in Fusion](#setup-step-1--enable-the-mcp-server-in-fusion)
6. [Setup step 2 – Connect Fusion to Claude](#setup-step-2--connect-fusion-to-claude)
7. [Setup step 3 – Check the connection](#setup-step-3--check-the-connection)
8. [Setup step 4 – Install the skill](#setup-step-4--install-the-skill)
9. [Setup step 5 – Prepare your slicer](#setup-step-5--prepare-your-slicer)
10. [Using the skill](#using-the-skill)
11. [Reading the report](#reading-the-report)
12. [How the skill works – in detail](#how-the-skill-works--in-detail)
13. [Fits – why holes stay exact and pins change](#fits--why-holes-stay-exact-and-pins-change)
14. [Printing guide](#printing-guide)
15. [Parts nobody has printed yet – test coupons](#parts-nobody-has-printed-yet--test-coupons)
16. [Troubleshooting](#troubleshooting)
17. [FAQ](#faq)
18. [How this repository works](#how-this-repository-works)
19. [Contributing](#contributing)
20. [For the maintainer](#for-the-maintainer)
21. [Legal](#legal)

---

## Why this exists

Scaling a small brick part up 5× sounds trivial – load the mesh, type 500 %, print. In practice it fails in three ways:

1. **Facets.** Part meshes are low-poly. At 5× every round hole and pin becomes a visible polygon. Fusion or your slicer can't fix that – the mesh simply has no round surfaces.
2. **Fits.** Mesh dimensions are made for looks, not for printing. Pins are exactly as wide as the holes (they jam or snap when forced), axles are slightly too thin (they fall out). Printing adds its own tolerances on top.
3. **Consistency.** In a build with hundreds of parts, every small difference in scale, fit or print setting adds up.

brickscaler fixes all three: true CAD geometry, a tested fit table, and one consistent set of print settings per part type.

[↑ back to contents](#contents)

---

## What you get

For every part you run through the skill:

- A **Fusion design** with a clean, parametric solid at exactly 5×, next to the original mesh.
- **`<part ID>.step`** in your Downloads folder, rotated so your slicer puts the layer seam where it doesn't touch anything.
- A **report** in the chat: what was built, how closely it matches the mesh, the fits applied, and a complete **print-settings block** (orientation, layers, walls, supports, brim, seam, temperatures).
- A **confidence level**: *tested* (printed and confirmed), *derived* (uses only tested connection types) or *untested* – with an offer to print a small test coupon first.

[↑ back to contents](#contents)

---

## How it works – the short version

```
 your mesh (OBJ/STL)              Claude + brickscaler skill                 you
 imported in Fusion   ───────►  1 measure every vertex          ───────►  <ID>.step
                                2 list every feature                       print settings
                                3 rebuild as real CAD at 5×                feedback questions
                                4 apply fits to pins/axles
                                5 verify against the mesh
                                6 save, export, report
```

Claude talks to Fusion through Autodesk's official **Fusion MCP server**, which runs locally inside Fusion on your computer. Nothing about your design leaves your machine except what Claude reads to do the job.

[↑ back to contents](#contents)

---

## Requirements

| What | Notes |
|---|---|
| **Autodesk Fusion** (desktop) | Recent version that has the *Fusion MCP Server* option (Preferences → General → API). The web version does not work. |
| **Claude** | Claude desktop app, claude.ai (in a chat linked to your computer through the desktop app), Claude Code, or Cowork. Code execution / skills must be enabled. |
| **The Autodesk Fusion connector** | Free, from the connector directory in Claude. |
| **A mesh of the part** | OBJ or STL, one part per file, e.g. exported from Mecabricks, BrickLink Studio or an LDraw tool. |
| **A slicer** | The tested print profile is for Bambu Studio. Other slicers have the same settings under other names. |
| **A 3D printer** | Tested profile: PETG, 0.4 mm nozzle, Bambu Lab. Other setups work but start as *untested*. |

[↑ back to contents](#contents)

---

## Setup step 1 – Enable the MCP server in Fusion

1. Start **Fusion** and keep it running – the server only exists while Fusion is open.
2. Open **Preferences** (macOS: Fusion menu → Preferences; Windows: your profile icon → Preferences).
3. Go to **General → API**.
4. Tick **Fusion MCP Server (runs locally on this device)**.
5. Note the port. Default endpoint: `http://127.0.0.1:27182/mcp`.
6. Click **OK**.

> ⚠️ **Restart Fusion after enabling the server**, and whenever Claude can't find it later. In practice the connection often only works after a full Fusion restart (quit completely, reopen, open a design). This seems to be a quirk of the current MCP server, not something you did wrong. See [Troubleshooting](#fusion-is-running-but-claude-cant-find-it).

[↑ back to contents](#contents)

---

## Setup step 2 – Connect Fusion to Claude

Always **start Fusion first**, then Claude.

### Claude desktop app (and claude.ai chats linked to it)
1. Open the Claude desktop app → **Settings → Connectors**.
2. Click **Add** (top right) → **Browse connectors**.
3. Search for **Fusion** and install **Autodesk Fusion** ("Create, modify, and inspect CAD geometry in Fusion"). You don't need to enter a URL.
4. Don't confuse it with the *Autodesk Fusion Data* connector – that one is cloud-based and is not what this skill uses.
5. Fully quit the Claude app (macOS: Cmd+Q) and open it again.

### Claude Code
Add the local server as an HTTP MCP server:
```
claude mcp add --transport http fusion http://127.0.0.1:27182/mcp
```
If you changed the port in Fusion, use that port.

### Cowork
Add the Autodesk Fusion connector the same way as in the desktop app. Fusion has to run on the computer the session is linked to.

[↑ back to contents](#contents)

---

## Setup step 3 – Check the connection

1. Open a design in Fusion (an empty one is fine).
2. Start a **new** chat in Claude and ask: *"Create a 10 mm cube in Fusion."*
3. A cube appears → you're connected. Undo it.

If nothing happens, check that the connector shows its **Tool permissions** list under Settings → Connectors. An empty list means there is no connection yet.

**Command-line check** (macOS/Linux terminal): this sends the handshake an MCP client sends and must return JSON:
```
curl -s -X POST http://127.0.0.1:27182/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":0,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"test","version":"1"}}}'
```
- JSON with `serverInfo` → Fusion's server works; any remaining problem is on the Claude side (restart the Claude app).
- `Empty reply from server` or `Connection refused` → Fusion's server isn't answering: restart Fusion. To see what listens on the port: `lsof -nP -iTCP:27182 -sTCP:LISTEN` (should show Autodesk).

[↑ back to contents](#contents)

---

## Setup step 4 – Install the skill

**Recommended: Claude Code**, in the Claude desktop app (Code tab) or in a terminal. It runs on the same computer as Fusion, installs the skill straight from this repository, and can open a pull request when a part is done.

| | Claude Code | Chat (ZIP upload) |
|---|---|---|
| Install | from this repository | download and upload a ZIP |
| Update | update the plugin | upload the new ZIP |
| Finished part → this repository | Claude opens the pull request | without GitHub access, you get the files to upload yourself |

### Claude Code (recommended)

**Desktop app (Code tab)** – the `/plugin` screen isn't available there, so ask Claude in a local session:
- Install: *"Add the plugin marketplace jenchiers/brickscaler and install brick-scale@brickscaler."*
- Update: *"Update the brick-scale plugin."*

**Terminal** – install:
```
claude plugin marketplace add jenchiers/brickscaler
claude plugin install brick-scale@brickscaler
```
Update:
```
claude plugin marketplace update brickscaler
claude plugin update brick-scale@brickscaler
```

Then start a new session and type `/brick-scale:brick-scale-5x` followed by the part ID, e.g. `/brick-scale:brick-scale-5x 32073`.

**For pull requests (optional):** install the [GitHub CLI](https://cli.github.com) and sign in once with `gh auth login`. See [Contributing](#contributing).

### claude.ai and the Claude desktop app (chat)
1. Enable code execution: **Settings → Capabilities → Code execution and file creation** (Team/Enterprise: an owner enables skills for the organization).
2. Download **`brick-scale-5x.zip`** from the latest [release](../../releases). (Building it yourself: zip the folder `plugins/brick-scale/skills/brick-scale-5x` so that the folder itself is the top level of the zip.)
3. Go to **Customize → Skills** → **+** → **Upload a skill** → choose the ZIP.
4. Make sure the skill is switched **on**.

### Cowork
Customize → **Add marketplace from GitHub** → `jenchiers/brickscaler` → install **brick-scale**.

### Any other Agent-Skills-compatible tool
Copy the folder `plugins/brick-scale/skills/brick-scale-5x` into that tool's skills folder (often `~/.agents/skills/` or the tool's own location).

[↑ back to contents](#contents)

---

## Setup step 5 – Prepare your slicer

Create these presets once in Bambu Studio (or the equivalent in your slicer), so every part prints with the same settings:

| Preset | Based on | Change |
|---|---|---|
| **5× female** | your PETG profile | layer 0.20, walls 4–5, bed 80 °C, seam **Back** |
| **5× male** | your PETG profile | layer **0.16** (first layer 0.20), walls 8–9 or infill 100 %, part cooling 20–30 %, bed 80 °C, seam **Back**, tree supports (paint/enforce under collars only) |
| **5× axle (lying)** | 5× male | dried PETG, supports **off**, outer brim 8–10 mm with **brim-object gap 0**, 100 % infill, fan off for the first 2–3 layers, elephant-foot compensation **0–0.05** (export already has flats and square lower tips) |

In the arrange settings, switch **off "allow rotation"** – parts are exported pre-rotated for the seam. Full explanation in the [Printing guide](#printing-guide).

[↑ back to contents](#contents)

---

## Using the skill

### 1. Get a mesh
Export **one part per file** as OBJ (preferred) or STL. In Mecabricks-style exporters, choose the highest geometry quality and turn **off** logos on studs and bevels.

### 2. Import it into Fusion
- New design → **Insert → Insert Mesh** → your file.
- **Name the document after the part ID** (e.g. `60483`). The skill uses it for the file name and the registry. If you don't, Claude asks for the ID.
- Keep only the documents you need open – Fusion with many open documents responds slower and can time out.

### 3. Ask Claude
Examples:
- `/brick-scale:brick-scale-5x 32073` (Claude Code)
- *"Run brick-scale-5x on the open Fusion file."*
- *"Scale part 32140 5×."*
- *"Check Fusion, part 32073 – how would you print this?"*

Claude first lists everything it found (holes, slots, ribs…), then builds, verifies, saves and exports. Larger parts take a few minutes.

### 4. Print and give feedback
Print with the settings from the report. For *derived* and *untested* parts Claude asks how it fitted – answer those questions, it's how the skill learns.

Printed and it fits? Say *"32073 is done"* and Claude records it here with a [pull request](#contributing).

### Output
| Where | What |
|---|---|
| Fusion | the solid `<ID>_5x` next to the hidden or visible mesh; user parameters with the fit values; the document is saved |
| Downloads | `<ID>.step` (or `<ID> test.step` for a coupon); an existing file with the same name is overwritten |
| Chat | inventory, verification numbers, fits, print-settings block, confidence, feedback questions |

[↑ back to contents](#contents)

---

## Reading the report

```
PART 60483 – Liftarm thick 1×2   class F   status tested
File: ~/Downloads/60483.step (new) – exported rotated 90°, slot of the axle hole faces +Y
Fusion document saved: 60483
Geometry: max vertex deviation 0.005 mm · volume test 28 800 samples / 0 mismatches · curved faces: cylinders, tori
PRINT SETTINGS – profile F (PETG, 0.4, Bambu Lab)
  Orientation   holes vertical, as exported
  Layer height  0.20 mm (first layer 0.20)
  …
Confidence: tested on this part
```

- **class** – the part type that decides fits and print profile ([details](#part-classes)).
- **status** – *tested*, *derived* or *untested* ([details](#status-levels)).
- **max vertex deviation** – how far the original mesh points are from the new solid. Below 0.05 mm is a perfect rebuild; a little more at small rounded blends is mesh faceting.
- **volume test** – thousands of points compared inside/outside between mesh and solid. 0 mismatches = no feature missing or extra. (Not possible on meshes made of open shells; then it says *n/a*.)
- **fits** – only on male parts: how much clearance (+) or interference (−) each connection has against the exact hole.
- **exported rotated** – only rotation, never a change of shape or size. It points a no-contact zone to the back of the plate so *Seam = Back* hides the seam there.

[↑ back to contents](#contents)

---

## How the skill works – in detail

### The rules it never breaks
1. **Exactly 5×.** Every mesh point p becomes 5·p. Nothing is ever "fitted" by scaling.
2. **Real geometry.** It never scales the mesh and never converts the mesh. Every feature is rebuilt from measurements as true lines, arcs, cylinders, lofts and fillets.
3. **Complete.** It classifies *every* vertex of the mesh. It does not start building while any vertex is unexplained, and does not finish until verification proves nothing is missing.
4. **Female exact, male corrected.** Holes stay exactly 5×. Only pins, axles and their ribs get fit corrections.
5. **Saves after every change.**

### The workflow
1. **Inspect** – open documents, mesh size, triangle count.
2. **Measure** – all vertices, per height level and per hole axis, in all three directions; round-overs vs chamfers; through vs blind openings; screenshots from several sides.
3. **Inventory** – a list of every feature, original size and 5× size, posted in the chat before building.
4. **Build** – feature by feature in Fusion, checking the health of every step.
5. **Verify** – vertex deviation, volume test, dimension probes on every fit, face-type check (no flat facets on curved surfaces).
6. **Save and export** – STEP named after the part ID, pre-rotated for the seam.
7. **Report** – including the print settings.

### Part classes
| Class | What | Fits | Print profile |
|---|---|---|---|
| F | beams, liftarms, connectors with holes along one axis | none | F |
| F2 | parts with holes in several directions | none | F, orientation untested |
| M1 | axle-pins, pins with a collar | pin + axle | M1 |
| M2 | plain axles | axle | M2 |
| M3 | pins without axle (e.g. 2L/3L friction pins) | pin | M1-like, untested |
| X | new connection types: studs, gears, ball joints, clips | unknown | asks you first |

### Status levels
- **tested** – this part was printed and assembled with the listed profile.
- **derived** – the geometry is verified and it only uses connection types tested on other parts.
- **untested** – something new: class, connection type, size or orientation. The skill says so and offers a test coupon.

### The part registry
Every processed part gets a row in the skill (and a file `parts/<ID>.md` in this repository) with its geometry notes, the fits used and its print history. When you run a part that is already in the registry, the skill uses what was learned before.

[↑ back to contents](#contents)

---

## Fits – why holes stay exact and pins change

Printed parts never come out exactly like the model. Rather than adjusting every part, brickscaler adjusts **only the male side** of each connection:

- Every printed beam or connector stays exactly 5× and remains usable when fits are retuned later.
- Male parts are small and quick to reprint while dialling in.
- One table covers every part that uses the same connection.

### Current fit table (PETG, 0.4 mm, Bambu Lab)
All values are per side, against the **exact** 5× hole. + = clearance, − = interference.

| Connection | Target at 5× | Fit | Status |
|---|---|---|---|
| Axle arm (sides), upright | half-width 5.05 (hole 5.00) | −0.05 | tested |
| Axle tip, upright | radius 11.90 (hole 12.00) | +0.10 | tested |
| Axle arm (sides), lying | half-width 4.975 (hole 5.00) | +0.025 | tested (coupons) |
| Axle tip, lying | radius 11.80 (hole 12.00) | +0.20 | tested (coupons) |
| Pin body | radius 11.80 (hole 12.00) | +0.20 | tested |
| Collar | radius 15.30 (counterbore 15.50) | +0.20 | tested |
| Collar friction ribs | peak radius 12.20 | −0.20 | tested |
| Ramp ribs on the flexing slot | peak radius 12.30 | −0.30 | tested |
| Snap lip | peak radius 12.40 | −0.40 | tested |

How they were found: exact-mesh pins broke when forced in; +0.2 mm clearance on axles let them fall out; then three axle test stubs (0 / −0.05 / −0.10) – −0.05 was chosen because long axles through several holes and paint both add friction. Lying axles print differently and got their own test: 5.05 had to be hammered in, 4.90 was way too loose, 4.975 fits by hand.

The values are stored as **user parameters** in every Fusion design (`fit_axle_arm`, `fit_pin_body`, …), so you can see exactly what was applied.

[↑ back to contents](#contents)

---

## Printing guide

### Base settings (every part)
| Setting | Value | Why |
|---|---|---|
| Material / nozzle | PETG, 0.4 mm | tested setup |
| Nozzle | 245–250 °C | layer adhesion |
| Part cooling | 20–30 % | layer adhesion (PETG breaks at layer lines when cooled too hard) |
| Bed | 80 °C | 70 °C let large parts warp |
| Plate | dish soap + warm water, don't touch; smooth PEI → glue stick (release agent); textured PEI → nothing | grease kills PETG adhesion |
| First layer | 0.20 mm, bed levelling on | if lines are visible: Z-offset −0.02 or first-layer flow +5 % |
| Seam | **Back**, auto-arrange rotation **off** | parts are pre-rotated; a seam on a contact surface makes one insertion angle tight |
| Assembly | by hand, never hammer | if it needs force, the fit or the print is wrong |

### Profile F – beams, connectors (female)
Holes vertical as exported · 0.20 mm layers · 4–5 walls · no supports · brim ears on parts longer than ~100 mm or with corners (L/T shapes) · elephant-foot compensation default.

### Profile M1 – axle-pins, pins with collar (male)
**Upright, axle up, pin end on the plate** · **0.16 mm** layers · solid (8–9 walls or 100 %) · tree supports under the collar only.
- Never print an axle tip-down: the rounded tip becomes an overhang and leaves a ridge that jams in the hole.
- 0.16 vs 0.20: equal layer heights on male and female parts make the ridges lock into each other and grind. 0.16 against 0.20 slides smoothly. Don't use 0.10 – 2:1 still locks.
- Don't print these lying down: on a PLA support interface PETG doesn't stick at all, and PETG supports leave too much cleanup.

### Profile M2 – plain axles (in test)
**Lying, front-to-back, arms in an X** (as exported) · 0.16 mm · solid · no supports · brim with gap 0 or brim ears · elephant-foot compensation 0–0.05.
- Why lying: a 200 mm upright axle wobbles, its bottom end would print tip-down, and an upright axle snaps at a layer line when it bends. Lying, the layers run along the axle.
- Why the X: every downward face is 45°, so no supports, and all four arms come out the same.
- Check layer 1 in the slicer preview: two continuous lines along the whole axle, joined to the brim.

### Common print problems
| Symptom | Cause | Fix |
|---|---|---|
| Grinding / snagging when inserting | same layer height on both parts | male 0.16, female 0.20 |
| One insertion angle perfect, others tight | seam on a contact surface | seam Back, don't let the slicer rotate parts |
| Ridge about 5 mm from an axle end | that end printed tip-down | axle up (M1) or lying (M2) |
| Pin snaps at the slot | forced in / too much interference | current fit table, solid infill, push by hand |
| Corner lifts, step like a layer shift | warping | bed 80 °C, clean plate, brim ears |
| Visible lines on the bottom | first layer not squished | bed levelling, Z-offset −0.02, flow +5 % |
| Thin first layer disappears (lying axle) | elephant-foot compensation too high | 0–0.05 for that part |

[↑ back to contents](#contents)

---

## Parts nobody has printed yet – test coupons

There are thousands of parts; nobody will test them all. For a part that isn't in the registry, the skill:

1. **Makes an educated guess.** It classifies the part and compares its holes, pins and axles with the tested ones. If they all match, the part is *derived* and uses the tested settings.
2. **Says it plainly:** *"This part has not been printed with this skill before."*
3. **Offers a test coupon** – the smallest print that tests only what's new:
   - a thin slice (about 10 mm) of a part with a new kind of hole,
   - a short stub of a new male feature, three variants on one plate, marked with 1, 2 and 3 notches,
   - a 40 mm segment for a new print orientation (e.g. lying axles).
   Test it against a part you already printed (e.g. a 60483 block) instead of printing a new partner.
4. **Asks for feedback** – fit by hand, all angles and both ends, print defects, settings you changed, best notch.
5. **Records it** as a *part record*. Say **"done"** when the part is printed and fits: with GitHub access, Claude opens a pull request that adds the part to this repository, or updates it if there is something new. Without push access it asks you first.

[↑ back to contents](#contents)

---

## Troubleshooting

### Fusion is running, but Claude can't find it
This is the most common problem, and usually fixed by restarting in the right order:
1. **Save** your Fusion work.
2. **Quit Fusion completely** (macOS: Cmd+Q; if it hangs: Force Quit) and start it again. Open a design.
3. Check **Preferences → General → API → Fusion MCP Server** is still ticked.
4. **Quit the Claude app completely** and start it again.
5. Start a **new** chat.

Fusion's MCP server often only becomes reachable after a full Fusion restart – after enabling it, after Fusion has been open for a long time, or after a crash or update. Restarting Fusion first and Claude second is the reliable fix.

### Calls time out ("did not respond within …")
Fusion is busy or hung: an open dialog, a long recompute, many open documents, or a pending update. Close dialogs, close documents you don't need, and if it persists restart Fusion (and then the Claude app). Nothing is changed by a read-only call that timed out.

### "Server unavailable" / the Fusion tools disappeared
The connector lost Fusion. Restart Fusion, then the Claude app.

### The connector log says "transport closed" right after start
The connector started but Fusion's server didn't answer. Run the [command-line check](#setup-step-3--check-the-connection). JSON back → restart the Claude app. Empty reply → restart Fusion.

### Claude says "Part Design documents can only contain one component"
Normal: the skill builds everything in the root component. If you see it as an error, the skill retries in the root.

### Claude can't save the STEP to Downloads
The export runs inside Fusion. Fusion needs permission to write to Downloads (macOS: System Settings → Privacy & Security → Files and Folders → Fusion).

### The STEP opens at the wrong size in the slicer
STEP files carry their unit (mm). If your slicer asks, choose millimetres; never scale in the slicer.

### The rebuilt part doesn't match the mesh
Tell Claude what looks different. The skill checks every vertex, but meshes can contain odd details; it will measure that area again and rebuild.

### Print problems
See [Common print problems](#common-print-problems).

[↑ back to contents](#contents)

---

## FAQ

**Can I use another scale?**
The skill is built around 5× (fits, coupons and profiles). Other scales need their own fit tables – fork it and call it something else.

**Can I use PLA / ABS / another printer?**
Yes, but the fits are only tested for PETG on a Bambu Lab printer with a 0.4 nozzle. The skill flags other setups as untested and offers coupons. Please contribute a profile when you've dialled one in.

**Do I need Bambu Studio?**
No. Every setting has an equivalent in PrusaSlicer, OrcaSlicer and Cura (seam position, elephant-foot compensation, brim-object gap, tree supports).

**Why STEP and not STL?**
STEP keeps the true round surfaces; your slicer turns them into a fine mesh itself. Exporting STL would bring facets back.

**Does Claude change my mesh?**
No. The mesh stays in the design untouched; the solid is built next to it.

**Where do the part names and numbers come from?**
The numbers are the design numbers printed on most parts and used by part databases. They're used only to identify geometry.

**Can it do studs and regular bricks?**
Not tested yet. Studs and anti-studs are a new connection type (class X): the skill asks first and suggests a coupon. Contributions very welcome.

[↑ back to contents](#contents)

---

## How this repository works

```
brickscaler/
├── README.md                          this file
├── CONTRIBUTING.md                    how to contribute (short version)
├── LICENSE                            MIT
├── .claude-plugin/marketplace.json    makes the repo a Claude Code / Cowork plugin marketplace
├── plugins/brick-scale/
│   ├── .claude-plugin/plugin.json     plugin manifest – the version lives here
│   └── skills/brick-scale-5x/         ← the skill itself (this folder is what gets zipped)
│       ├── SKILL.md                   the instructions Claude follows (self-contained)
│       ├── parts/                     part registry: one file per part ID + template
│       ├── profiles/                  print profiles (material–nozzle–printer) with their own fit tables
│       └── scripts/fusion_helpers.py  reusable Fusion API functions
└── .github/
    ├── ISSUE_TEMPLATE/                print-report form, part request form
    ├── pull_request_template.md       checklist for contributors
    └── workflows/release-skill-zip.yml  publishes a new release + ZIP automatically
```

- **SKILL.md** contains everything needed to run (rules, workflow, fit table, print profiles, a summary of the registry). Claude reads `parts/` and `profiles/` too when they're present.
- **parts/** grows with every printed part. The status in each file is the source of truth.
- **profiles/** holds one file per setup. New setups start as *untested* and become *tested* value by value.
- **Releases are automatic**: when a merged pull request raises the `version` in `plugin.json`, a GitHub Action creates the tag, the release and the `brick-scale-5x.zip` that claude.ai users upload.

[↑ back to contents](#contents)

---

## Contributing

Anyone can contribute. The maintainer reviews and merges pull requests – everything else is self-service. The full checklist is in [CONTRIBUTING.md](CONTRIBUTING.md).

### The easy way: say "done" (Claude Code)
A pull request is a proposed change: nothing in this repository changes until the maintainer merges it. With the skill installed and the GitHub CLI signed in, Claude prepares it for you:

1. Print the part and try the fit.
2. Say *"32073 is done"*. Claude asks how it fitted if you haven't said so.
3. Claude compares the part with this repository:
   - **new part** → adds `parts/<ID>.md` and the row in SKILL.md;
   - **known part with a new result** → updates both and adds a line to the print history;
   - **nothing new** → no pull request.
4. Claude opens the pull request and gives you the link. If you can't push to this repository, it asks first and then uses a fork: the pull request is public, under your GitHub account.
5. The maintainer reviews and merges it. Claude never merges.
6. After the merge a new version is released. Update the plugin to get it.

A failed print or a planned retry isn't "done"; failed attempts go into the print history once the part is. If only a test coupon fitted, it is recorded but the part doesn't become *tested*. Without GitHub access, Claude gives you the files to upload through the GitHub website.

### Report a print (no Git needed)
Open a new issue → **Print report**. Paste the *PART RECORD* block the skill gave you, say how it fitted, add photos. Someone (or you, with Claude's help) turns it into a pull request.

### Add or update a part by hand (pull request)
1. Fork the repository, create a branch.
2. Copy `parts/_template.md` to `parts/<ID>.md` (or edit the existing file) – Claude can fill it in from its part record.
3. Add or update the row in **SKILL.md §4.2**.
4. Set the status honestly: **tested** only if that part was printed and assembled.
5. Raise the patch version in `plugins/brick-scale/.claude-plugin/plugin.json` (e.g. 1.0.0 → 1.0.1).
6. Open a pull request and fill in the checklist.

### Add a print profile
Copy `profiles/petg-0.4-bambu.md` → `profiles/<material>-<nozzle>-<printer>.md`, mark every value *untested*, and promote values to *tested* with coupon results (describe the test in the Status column). Raise the minor version (1.0.x → 1.1.0).

### Change a fit value or a rule
Only with a test print that shows the change is better. Describe the test in the pull request and in the Status column. Raise the minor version.

### Never commit
Meshes (OBJ/STL), STEP, 3MF, F3D or G-code files. The `.gitignore` blocks them – please don't force them in. Measurements, notes and photos only.

[↑ back to contents](#contents)

---

## For the maintainer

Your only job is reviewing pull requests. Everything else is automated.

**Review checklist**
- No model files (OBJ/STL/STEP/3MF/F3D/G-code) in the diff.
- `status: tested` only with a described print result.
- Fit or profile changes come with a described test.
- The part file and the SKILL.md row agree.
- `version` in `plugin.json` is raised (patch for parts, minor for profiles/fits/rules, major for breaking changes).
- No personal data in the files.

**After merging** nothing else is needed: if the version changed, the release workflow creates `v<version>`, the GitHub release and the ZIP. If a merge forgot to bump the version, no release is made – merge a small version bump.

**Repository settings (once)**
- Settings → General: enable Issues; optionally Discussions.
- Settings → Rules → Rulesets: protect `main` – require a pull request before merging. If you are the only one with write access, set **Required approvals** to **0**: GitHub doesn't let you approve your own pull requests, so with 1 you can't merge them. Set it back to 1 when you add someone with write access.
- Settings → Actions → General → Workflow permissions: *Read and write* (needed to create releases).
- Add topics: `agent-skills`, `claude`, `3d-printing`, `fusion360`, `bambu-studio`.

[↑ back to contents](#contents)

---

## Legal

- LEGO® is a trademark of the LEGO Group, which does not sponsor, authorize or endorse this project. Part numbers are used only to identify geometry. This project is non-commercial.
- This repository contains **no meshes and no exported models** – only measurements, procedures and print results. Respect the licence of wherever your meshes come from, and print for personal use.
- Autodesk Fusion is a trademark of Autodesk, Inc. Claude is a product of Anthropic. Neither is affiliated with this project.
- Code and documentation: [MIT licence](LICENSE).

[↑ back to contents](#contents)
