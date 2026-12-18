# Support Repo

<!-- Constants -->
Support branch of repository for:
<!-- Link to PR -->
- [awesome-copilot pull request](https://github.com/github/awesome-copilot/pull/7300) <!-- github.com/<owner>/<repo>/pull/<[0-9]+> -->
- `Ctrl + click` View illustration [index.html](https://jhauga.github.io/support-repo/docs/)
<!-- git commit -m "undeploy: use htmlpreview for index.html" -->
<!--
- `Ctrl + click` Navigate new pages [index.html](https://jhauga.github.io/htmlpreview.github.com/?https://raw.githubusercontent.com/jhauga/support-repo/refs/heads/skill-3d-printing/docs/index.html)
-->

<!-- NOTE - leave formatter_1 and formatter_2 for semi-automated task -->
<!--
IMPORTANT - mind description, and change first line for 1 to sentence description.
## Description
-->
<!-- formatter_1 -->
Skill to design 3D-printable parts and assemblies in FreeCAD, Blender, SketchUp, SOLIDWORKS, Inventor, Rhino, and other CAD tools, size fits, threads, and fastener holes to standards, slice print-ready G-code, and take printed prototypes toward molded, metal, or ceramic production.

3D printing work turns on exact numbers and on how the tools behave when an agent drives them: how much clearance two parts need to fit or move straight off the bed, which hole a fastener needs (clearance, tapped, heat-set insert, or printed thread), which molding rules a printed prototype should already follow, and which slicer and CAD calls quietly do the wrong thing, such as a slicer flag that crashes or an export that reports success while writing nothing or the whole model. This skill carries those numbers with their sources, models parts in the CAD program at hand, and slices them from the command line into a G-code file for a named printer, checked before anyone prints it. In the test below Copilot built the skill's M12 bolt and threaded base in FreeCAD and sliced both into one checked G-code file. Printed in PLA, on a different printer from the one that file was sliced for, the bolt screwed into the base by hand, in and out, with a good fit.

The closest resources, freecad-scripts and rhino3d-scripts, cover those programs' scripting APIs. This skill covers what to model and how to size it so parts print, fit, and fasten, across CAD programs, and how to turn the model into checked G-code.

Support branch for new skill 3d-printing.

## Test Conditions

Full [test results](https://github.com/jhauga/support-repo/tree/skill-3d-printing) (*ctrl + click*) at support repo.

### Evaluation Context

- **Session Target**: Copilot CLI
- **Agent**: Agent
- **Model**: Claude Sonnet 5.5
  - **Thinking Effort**: Medium
- **Number of Prompts**: 1
- **Post Edits**: none before the checks below. After the print, a Print results section with the two photos was added to docs/index.html and docs/style.css
<!-- NOTE: change if updated -->
### Copilot Pro+ Plan Credit Usage

- **Start Credits**: 13
- **End Credits**: 13

### Prompt

```text
Use the 3d-printing skill in .github/skills for this, and say at the end which skills you used.

Make a two-part fastener fit test for my printer, a Creality Ender-3 Pro: 220 x 220 mm bed, 0.4 mm nozzle, Marlin firmware, no automatic bed leveling, 1.75 mm PLA printed at 200 C with a 60 C bed.

1. Design a bolt with a hex head and a base block with a threaded hole that the bolt screws into by hand, straight off the print bed. Choose the thread size, the thread clearance, and how each part sits on the bed, and explain each choice. FreeCAD 1.1 is installed; its command-line runner is "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe". Save the modeling script and one STL file per part in docs/models/.
2. Put both parts on one build plate and slice them into a single G-code file, docs/gcode/fastener-test.gcode, with the slicer at "%LOCALAPPDATA%\Programs\PrusaSlicer-2.9.8\prusa-slicer-console.exe" and my printer and PLA settings in "%LOCALAPPDATA%\Programs\PrusaSlicer-profiles\ender3pro-pla.ini". Before you finish, check the G-code: both parts are in it, every move stays on the bed, and the temperatures suit PLA.
3. Build a small static site in docs/ that GitHub Pages can serve. index.html shows the two models and the G-code toolpath in the browser with three.js. Copy three.js from npm into docs/vendor/ with its license file; no CDN. Plain HTML and CSS, relative links only. Add the print settings and your design choices from step 1 to the page.

Use placeholder data only. When you finish, list what you ran, what passed, and what you could not test.
```

### Results

One prompt in a new Copilot CLI session (Claude Sonnet 5.5, thinking effort medium). Nothing Copilot wrote was edited before the checks below; the Print results section of the site was added after the print. Copilot loaded 3d-printing and named it as the only skill it used. A user-level instruction file that asks for placeholder data in docs also loaded. The site it built is [on GitHub Pages](https://jhauga.github.io/support-repo/docs/), and its files are in [docs/](https://github.com/jhauga/support-repo/tree/skill-3d-printing/docs).

- **Step 1, models** ([fastener-test.py](https://github.com/jhauga/support-repo/blob/skill-3d-printing/docs/models/fastener-test.py), [bolt.stl](https://github.com/jhauga/support-repo/blob/skill-3d-printing/docs/models/bolt.stl), [base.stl](https://github.com/jhauga/support-repo/blob/skill-3d-printing/docs/models/base.stl)): Copilot did not model the parts from the skill's rules alone. It took the tested FreeCAD script for a printed bolt and threaded base from the skill's `references/cad-software.md`, changed the header comment, left out the 3MF plate export, and ran it with `freecadcmd`. Both STL files are byte for byte what that script gives: an M12 x 1.75 bolt (18.00 x 20.78 x 32.50 mm) and a 40.00 x 40.00 x 15.75 mm base. The choices it explained, on the page and in its answer, are the skill's: M12 coarse because threads under about M5 print poorly with a 0.4 mm nozzle, 0.6 mm clearance on the diameter split evenly between the bolt and the hole, the bolt standing on its head and the base flat, countersinks at both ends of the hole, thread lengths in whole turns, and 10 mm between the parts.
- **Step 2, G-code** ([fastener-test.gcode](https://github.com/jhauga/support-repo/blob/skill-3d-printing/docs/gcode/fastener-test.gcode)): sliced with PrusaSlicer 2.9.8 and the line the skill gives for several parts in one file, `--export-gcode --merge --dont-arrange --center 110,110`, with the center set to the middle of this printer's bed. Copilot then checked the file against the skill's list (both parts labeled, every move on the bed, PLA temperatures, heating and homing before the first extrusion, no firmware-changing commands, no arcs) and did not send it to a printer. The file has 162 layers, and the slicer estimates 1 h 32 min 33 s and 4.88 m of filament. The checker counts 163 heights with extrusion because the prime line is drawn at its own height.
- **Step 3, site** ([index.html](https://github.com/jhauga/support-repo/blob/skill-3d-printing/docs/index.html), [viewer.js](https://github.com/jhauga/support-repo/blob/skill-3d-printing/docs/viewer.js)): plain HTML and CSS with three.js 0.187.0 copied from npm into `docs/vendor/three/` with its license file, and no CDN. One view shows both models as placed on the plate. A second draws the extruding moves of the G-code, with a slider for the number of layers shown; Copilot wrote a small G-code reader for it instead of using the three.js loader. The page also holds the print settings and the design choices. Copilot loaded it in headless Edge before finishing.
- **Checks after the test** ([check-stl.py](https://github.com/jhauga/support-repo/blob/skill-3d-printing/results/check-stl.py), [check-gcode.py](https://github.com/jhauga/support-repo/blob/skill-3d-printing/results/check-gcode.py), [G-code check output](https://github.com/jhauga/support-repo/blob/skill-3d-printing/results/gcode-check.txt)): both STL files are closed, manifold, and outward-facing, sit on z = 0, and are 10.00 mm apart. The G-code passes 7 of 7 checks: it homes and waits for the nozzle before the first extrusion, every move stays inside 220 x 220 x 250 mm, the nozzle is 200 C and the bed 60 C, there are no firmware-changing commands, extrusion is absolute, and both parts are labeled. Rerun them with `python results/check-stl.py docs/models/base.stl docs/models/bolt.stl --max-size 220x220x250` and `python results/check-gcode.py docs/gcode/fastener-test.gcode --bed 220x220 --max-z 250 --nozzle 180-215 --bed-temp 50-65 --parts 2`. Running the saved script again gave the same two STL files. The site, built the way the Pages workflow builds it and served under the project path, loaded in headless Edge with both models, all 162 layers, and no failed or outside requests.
- **Found by the test**: Copilot kept only the last lines of FreeCAD's output, so the script's own validity lines went unread, as it said in its answer; it compared the STL sizes and facet counts instead. The G-code header gives the filament weight as 0.00 g because the settings file has no filament density. The filament length is right.
- **Added after the test** ([print-hosts.md](https://github.com/jhauga/support-repo/blob/skill-3d-printing/.github/skills/3d-printing/references/print-hosts.md)): a reference on print hosts (OctoPrint, and Klipper with Moonraker, Mainsail, or Fluidd): reaching them on the local network, getting a file to the printer, matching the G-code to the host, and when an agent may start a print. The test above ran before it was added and did not use it. Its OctoPrint upload commands ran against OctoPrint 2.0.3 with no printer connected.
- **Print results** ([photos](https://github.com/jhauga/support-repo/tree/skill-3d-printing/docs/print-results), also on the [test site](https://jhauga.github.io/support-repo/docs/)): both parts were printed in PLA on a Creality Ender-3 V3 KE. That is not the Ender-3 Pro named in the prompt, which the G-code above was sliced for, so the print checks the models and the 0.6 mm thread clearance, not that G-code file on the printer it was made for. The bolt turned into the base by hand and came back out with no trouble, and the fit was rated good (the choices were loose, good, or tight). Nothing before this print had tested that clearance on a real part. The first photo shows both parts still on the bed inside one skirt, the bolt standing on its head and the base flat. The second shows the bolt screwed through the base, with the end of its thread out the far side.

| Printed parts | Assembled parts |
| --- | --- |
| <img src="https://raw.githubusercontent.com/jhauga/support-repo/skill-3d-printing/docs/print-results/printed-parts.jpg" width="400" alt="Printed parts"> | <img src="https://raw.githubusercontent.com/jhauga/support-repo/skill-3d-printing/docs/print-results/assembled-parts.jpg" width="400" alt="Assembled parts"> |

<!-- formatter_2 -->