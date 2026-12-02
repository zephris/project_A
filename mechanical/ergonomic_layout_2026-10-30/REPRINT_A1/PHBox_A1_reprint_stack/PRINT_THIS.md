# Replacement print files — prepared 2 November 2026

Use this **triangular-dovetail revision of the wider-layout PLA fitment mock**.
The panel split lines and mating edges changed, and the stack was freshly sliced
in Bambu Studio. All quarters of each panel family must be replaced together.

## Open these files

1. **[reprint_stack_project.3mf](reprint_stack_project.3mf)** — editable Bambu
   Studio project for reviewing the 26 named parts and material assignments.
2. **[reprint_stack.gcode.3mf](reprint_stack.gcode.3mf)** — sliced print file.
3. **[PHBox_A1_reprint_stack.zip](PHBox_A1_reprint_stack.zip)** — download package
   containing both files, individual STLs, profiles, reports and instructions.

Keep the multipart assembly intact. Do not auto-arrange, scale, or drop the
elevated parts independently to the bed. The existing job uses **A1, 0.4 mm
standard stainless nozzle, Textured PEI, AMS Lite, print by layer**. Use PLA for
every part and the scaffold, PETG for the release interfaces. Confirm these
match the actual printer/nozzle and map the two materials to their loaded slots
before starting manually.

## Reprint these 26 pieces

| Group | Files |
|---|---|
| Top cover, four quarters | [1](STL/top_acrylic_SURROGATE_QUARTER_1.stl), [2](STL/top_acrylic_SURROGATE_QUARTER_2.stl), [3](STL/top_acrylic_SURROGATE_QUARTER_3.stl), [4](STL/top_acrylic_SURROGATE_QUARTER_4.stl) |
| Bottom cover, four quarters | [1](STL/bottom_acrylic_SURROGATE_QUARTER_1.stl), [2](STL/bottom_acrylic_SURROGATE_QUARTER_2.stl), [3](STL/bottom_acrylic_SURROGATE_QUARTER_3.stl), [4](STL/bottom_acrylic_SURROGATE_QUARTER_4.stl) |
| Switch plate, four quarters | [1](STL/switch_plate_QUARTER_1.stl), [2](STL/switch_plate_QUARTER_2.stl), [3](STL/switch_plate_QUARTER_3.stl), [4](STL/switch_plate_QUARTER_4.stl) |
| Lower spacer, four quarters | [1](STL/bottom_spacer_QUARTER_1.stl), [2](STL/bottom_spacer_QUARTER_2.stl), [3](STL/bottom_spacer_QUARTER_3.stl), [4](STL/bottom_spacer_QUARTER_4.stl) |
| Upper spacer, four quarters | [1](STL/top_spacer_QUARTER_1.stl), [2](STL/top_spacer_QUARTER_2.stl), [3](STL/top_spacer_QUARTER_3.stl), [4](STL/top_spacer_QUARTER_4.stl) |
| Option-button retainer | [option_retainer.stl](STL/option_retainer.stl) |
| Two replacement foam-height gauges | [pad 1](STL/pad_1_1_INSTALLED_HEIGHT_GAUGE.stl), [pad 7](STL/pad_1_7_INSTALLED_HEIGHT_GAUGE.stl) |
| Three PLA blanking plugs | [1](STL/button_blank_PLA_trial_1.stl), [2](STL/button_blank_PLA_trial_2.stl), [3](STL/button_blank_PLA_trial_3.stl) |

**Reuse** the screen frame and mounts, six option plungers, heatsink mock and its
mounts, case posts, washers and USB collar gauges. The old bottom cover and
upper-spacer quarters 1/2 now need replacement too, so every mating edge matches.
Real lower foam pads 1 and 7 also need recutting using the new profiles; the
printed gauges do not replace cushioning foam.

## Time, material and separation

The stacked job estimates **44 h 02 min**, **503.3 g PLA + 154.2 g PETG**, including
supports, tower and purge. Have approximately **625 g PLA and 200 g PETG** available.
There are 124 AMS material changes. Each elevated layer has supported separation,
with PETG on both model-facing sides of the panel gaps. If this material pair
has not been trialled, use the retained
[separator trial](../../sandwich_17mm_2026-10-08/MOCK_ONLY/STACK_A1/separator_trial.gcode.3mf)
first. Let the job cool and separate from the top downward.

The keys use rounded triangular arrowheads, captured shoulders and flared roots.
The design neck is 4.8 mm rather than the earlier 4 mm; head/root width envelope
is 6.6 mm and depth envelope 3.4 mm. Stronger printed joints are not established
until a physical load/fit trial is done.

For the dovetails, print the [six-piece PLA fit coupon](coupons/joint_fit.3mf)
before the panel set. It tests 0.15/0.20/0.25 mm clearance per face; the panel
files use 0.20 mm. Assemble quarters 1, 2, 3, then 4 on a flat jig, lowering each
vertically into its matching notches. They register in XY but do not lock in Z.
See [stacked versus individual print estimates](INDIVIDUAL/README.md) for a
lower-support alternative to the single stacked job.

**Recommended time-saving plan:** print the 20 panel quarters as separate flat
jobs, then print [all six small pieces together](INDIVIDUAL/small_parts.gcode.3mf).
The estimate is **28 h 11 min**, **374.0 g PLA + 71.7 g PETG**, across 21 jobs.
Printing every piece separately totals **31 h 07 min** across 26 jobs. Manual
bed clearing, cooling and changeovers are additional. The linked comparison
lists each quarter's print file and individual time.

![Bed layout and stacking order](review/bed-and-stack-layout.png)

See [the full guide](README.md) for material breakdown and limitations, and the
[fresh preflight](review/preflight.json) for hashes and file checks. These are
unpowered mock parts: acrylic, aluminium and real foam are separate final parts.

## CAD inspection

[Panel inventory STEP](STEP/reprint_parts.step) and
[triangular fit-coupon STEP](STEP/joint_coupon.step) are supplied for inspection.
The native snapshots were reviewed. CAD Viewer startup did not complete in this
session; open these saved files in OCP or another STEP viewer. The inventory is
laid out as separate pieces, not at installed case positions.
