# Description

## Summary

Fixes #480. With **Print sequence: By object**, the toolhead can hit an object that is already finished during a filament change, on the way to the next object, or at the end of the print. The slicer shows no warning.

This PR keeps those moves about 1 mm above the tallest finished object, and only goes back down once the nozzle is over the object being printed. The change is in the slicer, so it needs no profile edits: it covers every preset whose filament change uses `z_after_toolchange`, and saved projects once they are sliced again.

The path across the bed is the same before and after; what changes is its height:

![Toolhead moves before and after](https://raw.githubusercontent.com/luicfrr/CrealityPrint/d574be45ce3b923a05bab3c732ddb7310b78e2e7/notas-linux/pr-by-object-clearance/paths.png)

## Root cause

- **K2 series:** `change_filament_gcode` lifts to `max_layer_z + 0.8`, then goes back down with `G1 Z{z_after_toolchange}` *before* the `T` command. The cut, the purge and the way back happen at print height. weltonrodrigo traced this in #480, and it is also reported as OrcaSlicer/OrcaSlicer#17877.
- **SPARKX i7 and Hi:** `change_filament_gcode` has no by-object lift at all.
- **Travel to the next object:** it is done at `m_max_layer_z`, the exact top of the tallest object, with no clearance.
- **Hi, end of the print:** `machine_end_gcode` runs `G1 X0 Y180` at the height of the last object, through any taller one.

## Fix

- `GCode` remembers the top of the tallest object finished so far (`m_finished_objects_max_z`). `z_above_finished_objects()` returns that height + 1 mm, or the current Z if it is higher.
- `z_after_toolchange` is set to that height. The presets already use it for their lift, so the whole filament change stays up. After a filament change the writer already travels in XY first and lowers Z afterwards, so nothing else is needed for the way back.
- The travel to the next object uses the same height.
- The nozzle is lifted to it before the end G-code.

Until the first object is finished, and when printing by layer, the value stays 0 and nothing changes.

## Evidence

I sliced the same three-object plate with the current sources (release-261230 sync), with and without this change, using `--cli`: a 20 mm object printed first, a 10 mm one that changes colour at 5 mm, and a 4 mm one. A script then looked for moves where the nozzle or the toolhead (`extruder_clearance_radius / 2`, `nozzle_height` above the tip) overlaps a finished object below its top.

| Printer | Z at the `T` commands, before | Z at the `T` commands, after | Moves through a finished object |
|---|---|---|---|
| Creality K2 Pro 0.4 | 5.0 / 10.0 mm | 21.0 / 21.0 mm | 1 → 0 |
| SPARKX i7 0.4 | 5.4 / 10.4 mm | 21.4 / 21.4 mm | 2 → 0 |
| Creality Hi 0.4 | 5.0 / 10.0 mm | 21.0 / 21.0 mm | 1 → 0 |

![Nozzle height during the filament change](https://raw.githubusercontent.com/luicfrr/CrealityPrint/5d92f5d8ff271ef0913d3f3da55f72ca10b2e668/notas-linux/pr-by-object-clearance/height.png)

K2 Pro, first colour change, before and after:

```diff
-G2 Z5.4 I0.86 J0.86 P1 F10000 ; spiral lift a little from second lift
+G2 Z21.4 I0.86 J0.86 P1 F10000 ; spiral lift a little from second lift
 G0 Z20.8 F900
 G1 X0 Y160 F30000
-G1 Z5 F600
+G1 Z21 F600
 T1
```

The printed objects do not change: the extrusion moves and their heights are identical before and after on the three printers. A by-layer print of the same plate on the i7 gives the same G-code, except for the random UUID in the header.

To reproduce it, the test projects and the script are [here](https://github.com/luicfrr/CrealityPrint/tree/5d92f5d8ff271ef0913d3f3da55f72ca10b2e668/notas-linux/pr-by-object-clearance):

```bash
CrealityPrint --cli --allow-newer-file --slice 0 --need-gcode-file --outputdir out k2pro.3mf
python3 check.py out/plate_1.gcode
```

## Limits

- This was checked in the exported G-code, **not on a printer**. The moves the firmware makes by itself after `T` are not in the G-code; they now start from the raised Z.
- A pause or a filament refill in the middle of the print is run by the firmware at its own height, so this PR does not change it.
- Presets whose `change_filament_gcode` has no Z move are not lifted during the filament change.
- Built on Linux (Flatpak) only. The code is platform-independent.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
