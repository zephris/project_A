# Marked flat-bed A1 replacement mock — 2 November 2026

**Current print set: six flat beds, plus one supported plug bed.** The 20 quarters,
option retainer and two rigid foam-height gauges print without generated supports.
The three **one-piece PLA plug trials keep their clip geometry, with PLA support
stands and thin PETG contact layers**.
There is no two-piece plug or bonding step. All 26 replacement pieces have engraved IDs.
Six separately marked joint coupons are optional and should be trialled first.

Use **Bambu Studio, A1, 0.4 mm standard stainless nozzle, Textured PEI and Bambu PLA**.
The files use 0.10 mm layers, two walls and 10% infill, by-layer printing, 220 °C nozzle
and 65 °C bed. Upper spacers are inverted so the USB-C roof starts on the bed.
Bridge speed is 25 mm/s. The flat beds have no brim; clean PEI and inspect adhesion.
The plug bed has a 3 mm brim, snug PLA support stands and **two 0.10 mm PETG contact
layers** between support and print. Both interface Z gaps are zero; PETG is a release
material, not an air gap. The inherited conservative PETG profile uses 245 °C and
8 mm³/s maximum flow. Keep the PLA/PETG assignments and map them to the loaded AMS
Lite slots. The other beds require PLA only. Remove supports carefully after cooling.

The nesting search tried 24 deterministic layouts using the projected body shapes,
including open frame regions. The selected six-bed layout carries **6 / 4 / 3 / 3 / 2 / 2
quarters**, with the small flat parts in spare space. This is the best result of that
search, not a proof that no denser arrangement exists. Parts have at least 3 mm projected
spacing, stock 256 mm machine limits and a checked 5 mm generated-path edge margin.
Keep each multipart bed intact: do not auto-arrange, scale or use sequential printing.
Each physical piece remains a separate named component in the editable projects.

![Actual bed footprints and IDs](review/bed-layouts.png)

## Print order and files

Print the coupon and plug trials first, then beds 01–06. Bed 01 exercises the upper
spacer pockets and roof details; check those bridges before continuing the full kit.
The plate numbers are separate jobs, not elevated layers in a single job.

| Parts | Sliced file / editable project | Estimate | PLA (g) | PETG (g) | Supports |
|---|---|---:|---:|---:|---|
| T15, F15, T20, F20, T25, F25 | [bed_00_coupon.gcode.3mf](bed_00_coupon.gcode.3mf) · [editable](bed_00_coupon_project.3mf) | 0 h 16 min | 1.5 | 0.00 | None |
| U1, U2, U4, U3, L3, R1, S4, G7, G1 | [bed_01_flat.gcode.3mf](bed_01_flat.gcode.3mf) · [editable](bed_01_flat_project.3mf) | 4 h 12 min | 56.0 | 0.00 | None |
| S3, L4, T3, S2 | [bed_02_flat.gcode.3mf](bed_02_flat.gcode.3mf) · [editable](bed_02_flat_project.3mf) | 3 h 05 min | 46.4 | 0.00 | None |
| S1, T4, B3 | [bed_03_flat.gcode.3mf](bed_03_flat.gcode.3mf) · [editable](bed_03_flat_project.3mf) | 2 h 34 min | 43.0 | 0.00 | None |
| L2, T2, B4 | [bed_04_flat.gcode.3mf](bed_04_flat.gcode.3mf) · [editable](bed_04_flat_project.3mf) | 2 h 58 min | 49.8 | 0.00 | None |
| L1, T1 | [bed_05_flat.gcode.3mf](bed_05_flat.gcode.3mf) · [editable](bed_05_flat_project.3mf) | 2 h 22 min | 38.4 | 0.00 | None |
| B1, B2 | [bed_06_flat.gcode.3mf](bed_06_flat.gcode.3mf) · [editable](bed_06_flat_project.3mf) | 2 h 15 min | 40.6 | 0.00 | None |
| P1, P2, P3 | [bed_plugs.gcode.3mf](bed_plugs.gcode.3mf) · [editable](bed_plugs_project.3mf) | 0 h 46 min | 6.3 | 2.25 | PLA stands / PETG contact |

**Required set: 18 h 13 min, 280.5 g PLA + 2.25 g PETG.** With optional coupons:
**18 h 29 min, 282.0 g PLA + 2.25 g PETG**, across eight
jobs. Allow cooling, bed clearing and printer calibration time in addition. Keep at
least 325 g PLA and 15 g PETG available for the complete set and trial allowance.

Only the plug bed generates supports, a prime tower and material-change purge.
It has **4 AMS changes**; the quarter beds have none.
The breakdown includes the optional coupons. Purge is inferred as total minus main
minus tower; printer startup/purge-line and calibration extrusion may be additional.
These are file estimates, not measured consumption.

| Category | PLA (g) | PETG (g) |
|---|---:|---:|
| Models and brim | 278.498 | 0.000 |
| Supports / release interfaces | 0.015 | 0.065 |
| Prime tower | 1.612 | 0.262 |
| Purge inferred from slicer totals | 1.911 | 1.926 |
| Total | 282.035 | 2.253 |

## Part IDs and assembly

T1–T4 = top cover, B1–B4 = bottom cover, S1–S4 = switch plate,
U1–U4 = upper spacer, L1–L4 = lower spacer, R1 = option retainer,
G1/G7 = rigid replacement foam-height gauges, P1/P2/P3 = plug trials.
The IDs are 0.10 mm recesses with approximately 0.68 mm strokes, so they add no height.
Quarters 3/4 sit toward the USB/screen edge; quarters 1/2 sit toward the palm edge.
Use the [existing-item ID chart](reuse-id-map.md) to label the reused mounts by hand.

![Installed quadrant positions](review/assembly-ids.png)

1. Test **T20/F20** coupon fit first: T = tongue, F = female recess, 20 = 0.20 mm
   clearance per face. The 15/25 pairs offer tighter/looser references. These six
   coupons test XY fit only, not strength or tall spacer registration.
2. For each family, lower quarters 1, 2, 3, then 4 into their matching triangular
   notches on a flat jig. Temporarily tape the back. These joints register XY;
   they do not lock Z. Replace all four quarters of every family together.
3. Assemble bottom cover B, lower spacer L and foam/gauges, then the PCB or current
   unpowered board mock. G1/G7 are rigid height gauges; actual foam provides damping.
4. Reuse the unchanged heatsink mock, insulating mount parts, screen frame/mounts,
   case posts and washers. Fit the switch plate S and option retainer R1, then upper
   spacer U and top cover T. Return U pieces to their installed orientation; their
   printing orientation is upside-down. Match every quadrant as shown above.
5. Fit the three P plugs only in unused 24 mm main-button openings. Orient their
   clips as in the [plug fit guide](../../button-blanks.md), especially near SW16.
   Check for stem contact, free travel and easy removal using the side grooves.
   PLA is a first-fit trial; repeated clip flexing is not qualified.

| ID | Individual mesh |
|---|---|
| T1 | [top_acrylic_SURROGATE_QUARTER_1.stl](../STL/top_acrylic_SURROGATE_QUARTER_1.stl) |
| T2 | [top_acrylic_SURROGATE_QUARTER_2.stl](../STL/top_acrylic_SURROGATE_QUARTER_2.stl) |
| T3 | [top_acrylic_SURROGATE_QUARTER_3.stl](../STL/top_acrylic_SURROGATE_QUARTER_3.stl) |
| T4 | [top_acrylic_SURROGATE_QUARTER_4.stl](../STL/top_acrylic_SURROGATE_QUARTER_4.stl) |
| B1 | [bottom_acrylic_SURROGATE_QUARTER_1.stl](../STL/bottom_acrylic_SURROGATE_QUARTER_1.stl) |
| B2 | [bottom_acrylic_SURROGATE_QUARTER_2.stl](../STL/bottom_acrylic_SURROGATE_QUARTER_2.stl) |
| B3 | [bottom_acrylic_SURROGATE_QUARTER_3.stl](../STL/bottom_acrylic_SURROGATE_QUARTER_3.stl) |
| B4 | [bottom_acrylic_SURROGATE_QUARTER_4.stl](../STL/bottom_acrylic_SURROGATE_QUARTER_4.stl) |
| S1 | [switch_plate_QUARTER_1.stl](../STL/switch_plate_QUARTER_1.stl) |
| S2 | [switch_plate_QUARTER_2.stl](../STL/switch_plate_QUARTER_2.stl) |
| S3 | [switch_plate_QUARTER_3.stl](../STL/switch_plate_QUARTER_3.stl) |
| S4 | [switch_plate_QUARTER_4.stl](../STL/switch_plate_QUARTER_4.stl) |
| L1 | [bottom_spacer_QUARTER_1.stl](../STL/bottom_spacer_QUARTER_1.stl) |
| L2 | [bottom_spacer_QUARTER_2.stl](../STL/bottom_spacer_QUARTER_2.stl) |
| L3 | [bottom_spacer_QUARTER_3.stl](../STL/bottom_spacer_QUARTER_3.stl) |
| L4 | [bottom_spacer_QUARTER_4.stl](../STL/bottom_spacer_QUARTER_4.stl) |
| U1 | [top_spacer_QUARTER_1.stl](../STL/top_spacer_QUARTER_1.stl) |
| U2 | [top_spacer_QUARTER_2.stl](../STL/top_spacer_QUARTER_2.stl) |
| U3 | [top_spacer_QUARTER_3.stl](../STL/top_spacer_QUARTER_3.stl) |
| U4 | [top_spacer_QUARTER_4.stl](../STL/top_spacer_QUARTER_4.stl) |
| R1 | [option_retainer.stl](../STL/option_retainer.stl) |
| G1 | [pad_1_1_INSTALLED_HEIGHT_GAUGE.stl](../STL/pad_1_1_INSTALLED_HEIGHT_GAUGE.stl) |
| G7 | [pad_1_7_INSTALLED_HEIGHT_GAUGE.stl](../STL/pad_1_7_INSTALLED_HEIGHT_GAUGE.stl) |
| P1 | [button_blank_PLA_trial_1.stl](../STL/button_blank_PLA_trial_1.stl) |
| P2 | [button_blank_PLA_trial_2.stl](../STL/button_blank_PLA_trial_2.stl) |
| P3 | [button_blank_PLA_trial_3.stl](../STL/button_blank_PLA_trial_3.stl) |

## Checks and limits

All 26 source meshes and six coupons are watertight single bodies. Their sizes and
volumes match native geometry; the 31 dovetail pairs retain the 0.20 mm face clearance
and original outline. Engraving removes material only; functional model envelopes
are unchanged. Saved Bambu component bounds match the source placements within 0.02 mm.
CRC, source hashes, A1 machine/nozzle/material declarations, original machine service
templates and full arc/deposition envelopes were checked. Flat beds contain zero
support extrusion; each plug has support below its clip arms. See the
[verification](verification.json), [file inspections](review/file-inspections.json)
and [mesh checks](../review/mesh-check.json).

Support-free here describes the **trial slices**, not a physical bridge qualification.
Spacer capture-pocket roofs and the retainer nut pockets still bridge. The DfAM tool
flags down-facing surfaces; its [measured facts](review/dfam/) and
[local ledge screen](review/overhang-review.json) do not prove anchoring or bridge sag.
R1 has sampled p05 wall thickness 1.000 mm and U3 1.145 mm, below the skill's conservative
1.2 mm supported-wall default. Their existing clearances are retained for the fit trial;
these thin details are not mechanically qualified. Small chamfer/tip samples are also
thinner than broad walls. Inspect the first prints before loading or tightening them.
Long slicer bridge-extrusion chords can cross supported infill and are not unsupported
gap measurements. No physical fit, adhesion, fatigue or powered thermal test was run.

This is a PLA **fitment mock**, with a plastic heatsink and rigid foam substitutes.
Use the specified final materials for the functional assembly. The wider PCB candidate
still requires its separate electrical-routing/DRC work before fabrication.

The [marked-part STEP](../STEP/reprint_parts.step) and [coupon STEP](../STEP/joint_coupon.step)
are inspection inventories, not installed assemblies. Native snapshots were visually
reviewed. CAD Viewer startup did not complete; the saved STEP files can be opened in OCP.
The former vertical-stack and individual files are pre-marking historical alternatives;
their embedded meshes differ from this set. Use the files linked above for this revision.

Regenerate from the project root using the existing CAD Python environment:
`src/reprint_parts.py`, `src/joint_coupon.py`, `check_jointed_parts.py`, `flat_beds.py`,
`slice_flat.ps1`, `verify_flat.py`, `check_flat_overhangs.py`, then `publish_flat.py`.
The CAD environment and parent case sources remain required. No printer was contacted.
