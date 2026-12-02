# Flat printing versus the stacked job

Actual Bambu Studio estimates for the current **rounded triangular dovetail** revision. Same 0.10 mm layers, two walls and 10% infill. Models are PLA; PETG support is used where needed. These are separate flat jobs, not a full bed printed sequentially by object.

| Plan | Jobs | Slicer time | PLA including waste | PETG including waste |
|---|---:|---:|---:|---:|
| One vertical stack | 1 | 44 h 02 min | 503.3 g | 154.2 g |
| Every piece separately | 26 | 31 h 07 min | 393.7 g | 87.1 g |
| 20 panel quarters separately + six small pieces together | 21 | 28 h 11 min | 374.0 g | 71.7 g |

The 21-job plan avoids repeating the small parts’ material changes on three separate plug jobs. Each panel is printed flat on the bed. Add bed clearing/cooling/changeover time between jobs. Totals use unrounded seconds; displayed times are rounded to minutes. The fit coupon is excluded.

## Panel quarters

| Assembly | Q1 | Q2 | Q3 | Q4 | Assembly total |
|---|---:|---:|---:|---:|---:|
| Top cover | [1 h 02 min](top_acrylic_SURROGATE_QUARTER_1.gcode.3mf) | [0 h 57 min](top_acrylic_SURROGATE_QUARTER_2.gcode.3mf) | [0 h 55 min](top_acrylic_SURROGATE_QUARTER_3.gcode.3mf) | [0 h 50 min](top_acrylic_SURROGATE_QUARTER_4.gcode.3mf) | 3 h 44 min |
| Bottom cover | [1 h 59 min](bottom_acrylic_SURROGATE_QUARTER_1.gcode.3mf) | [1 h 53 min](bottom_acrylic_SURROGATE_QUARTER_2.gcode.3mf) | [1 h 46 min](bottom_acrylic_SURROGATE_QUARTER_3.gcode.3mf) | [1 h 43 min](bottom_acrylic_SURROGATE_QUARTER_4.gcode.3mf) | 7 h 21 min |
| Switch plate | [0 h 47 min](switch_plate_QUARTER_1.gcode.3mf) | [0 h 43 min](switch_plate_QUARTER_2.gcode.3mf) | [0 h 32 min](switch_plate_QUARTER_3.gcode.3mf) | [0 h 29 min](switch_plate_QUARTER_4.gcode.3mf) | 2 h 30 min |
| Lower spacer | [1 h 22 min](bottom_spacer_QUARTER_1.gcode.3mf) | [1 h 16 min](bottom_spacer_QUARTER_2.gcode.3mf) | [0 h 57 min](bottom_spacer_QUARTER_3.gcode.3mf) | [1 h 10 min](bottom_spacer_QUARTER_4.gcode.3mf) | 4 h 45 min |
| Upper spacer | [1 h 36 min](top_spacer_QUARTER_1.gcode.3mf) | [1 h 31 min](top_spacer_QUARTER_2.gcode.3mf) | [3 h 22 min](top_spacer_QUARTER_3.gcode.3mf) | [1 h 32 min](top_spacer_QUARTER_4.gcode.3mf) | 8 h 01 min |

## Small pieces

| File | Time | PLA | PETG |
|---|---:|---:|---:|
| [option_retainer.gcode.3mf](option_retainer.gcode.3mf) | 0 h 28 min | 3.2 g | 1.1 g |
| [pad_1_1_INSTALLED_HEIGHT_GAUGE.gcode.3mf](pad_1_1_INSTALLED_HEIGHT_GAUGE.gcode.3mf) | 0 h 09 min | 0.3 g | 0.0 g |
| [pad_1_7_INSTALLED_HEIGHT_GAUGE.gcode.3mf](pad_1_7_INSTALLED_HEIGHT_GAUGE.gcode.3mf) | 0 h 10 min | 0.4 g | 0.0 g |
| [button_blank_PLA_trial_1.gcode.3mf](button_blank_PLA_trial_1.gcode.3mf) | 1 h 20 min | 10.1 g | 7.9 g |
| [button_blank_PLA_trial_2.gcode.3mf](button_blank_PLA_trial_2.gcode.3mf) | 1 h 20 min | 10.1 g | 7.9 g |
| [button_blank_PLA_trial_3.gcode.3mf](button_blank_PLA_trial_3.gcode.3mf) | 1 h 20 min | 10.1 g | 7.9 g |
| [small_parts.gcode.3mf](small_parts.gcode.3mf) | 1 h 50 min | 14.5 g | 9.3 g |

## Setup and assembly

A1, 0.4 mm standard stainless nozzle, Textured PEI. Check filament mapping for each job; jobs that need no PETG may use PLA only. Every file was checked for generated travel/arc bounds with 5 mm minimum edge clearance. No printer was contacted.

Print all four matching quarters of each panel family. Lower the joints vertically on a flat jig; they register in XY and need temporary tape to hold Z. Old plain-edge quarters are not interchangeable. The [main guide](../PRINT_THIS.md) identifies what can be reused.
