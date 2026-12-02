# Print in filename order — Bambu A1 mock kit

Open the numbered `.gcode.3mf` files in **Bambu Studio** and print one job at a time,
starting at 01. These are prepared slices for **A1 / 0.4 mm standard stainless nozzle /
Textured PEI / AMS Lite**. The outer filenames are numbered; embedded original bed
names may still appear in the app. The verified contents have not been altered.

1. Print **01** to test the triangular joints. It is optional if this exact fit has
   already been tested. Use the T20/F20 pair for the panels' 0.20 mm face clearance.
2. Print **02** for the three one-piece PLA plug trials. Map **PLA to model/support
   stands and PETG to release interfaces**. There are two 0.10 mm PETG contact layers,
   zero interface Z gaps and four AMS changes. Check fit and remove support carefully.
3. Print **03**, then inspect the upper spacer bridges before continuing.
4. Print **04–08** in order. These and 03 require PLA only and have no generated
   supports. Clear the bed and allow cooling between jobs.

Keep each multipart bed intact. Do not auto-arrange, scale or use sequential printing.
Confirm the actual machine/nozzle/materials and inspect the first layer when starting.

| Order | File to print | Part IDs | Estimated time* | PLA (g) | PETG (g) |
|---|---|---|---:|---:|---:|
| 01 | [01_joint_fit_coupons_OPTIONAL.gcode.3mf](01_joint_fit_coupons_OPTIONAL.gcode.3mf) | T15, F15, T20, F20, T25, F25 | 17 min | 1.49 | 0.00 |
| 02 | [02_trial_plugs_P1_P2_P3_PLA_PETG.gcode.3mf](02_trial_plugs_P1_P2_P3_PLA_PETG.gcode.3mf) | P1, P2, P3 | 47 min | 6.33 | 2.25 |
| 03 | [03_spacers_U1_U2_U3_U4_L3_S4_R1_G1_G7.gcode.3mf](03_spacers_U1_U2_U3_U4_L3_S4_R1_G1_G7.gcode.3mf) | U1, U2, U4, U3, L3, R1, S4, G7, G1 | 4 h 13 min | 56.01 | 0.00 |
| 04 | [04_quarters_S3_L4_T3_S2.gcode.3mf](04_quarters_S3_L4_T3_S2.gcode.3mf) | S3, L4, T3, S2 | 3 h 06 min | 46.36 | 0.00 |
| 05 | [05_quarters_S1_T4_B3.gcode.3mf](05_quarters_S1_T4_B3.gcode.3mf) | S1, T4, B3 | 2 h 34 min | 43.02 | 0.00 |
| 06 | [06_quarters_L2_T2_B4.gcode.3mf](06_quarters_L2_T2_B4.gcode.3mf) | L2, T2, B4 | 2 h 58 min | 49.84 | 0.00 |
| 07 | [07_quarters_L1_T1.gcode.3mf](07_quarters_L1_T1.gcode.3mf) | L1, T1 | 2 h 23 min | 38.39 | 0.00 |
| 08 | [08_quarters_B1_B2.gcode.3mf](08_quarters_B1_B2.gcode.3mf) | B1, B2 | 2 h 16 min | 40.59 | 0.00 |

*Individual estimates are rounded up to the next minute. Complete set including
coupons: about **18 h 29 min, 282.0 g PLA + 2.25 g PETG**, including the slicer's
support, tower and material-change purge estimates. Startup/calibration waste and
manual changeover time may be additional. Have approximately 325 g PLA and 15 g PETG
available. Only file 02 needs PETG; all model parts are PLA.

T = top cover, B = bottom cover, S = switch plate, U = upper spacer,
L = lower spacer, R1 = option retainer, G1/G7 = rigid foam-height gauges,
P1/P2/P3 = blanking plugs. Quarters 3/4 are at the USB/screen edge, 1/2 at the palm edge.
Replace all four quarters of each panel family together and reuse the unchanged mounts.

This is an unpowered fitment mock. Spacer bridge quality, thin details and plug fatigue
still require physical trials; the plastic heatsink and rigid gauges are mock substitutes.

The accompanying manifest maps each renamed file to its verified original and SHA-256.
No printer was contacted and no print was started. The full assembly guide remains
in the project at `REPRINT_A1/FLAT_BEDS/README.md`.
