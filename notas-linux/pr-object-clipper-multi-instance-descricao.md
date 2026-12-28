# Description

## Summary

Clicking, in the object list, an object that has several instances while color painting, Cut or another tool that clips the object is open crashes the app. This PR keeps the clipping radius when no instance is the active one.

## Symptom

1. Add an object and give it a second instance (copy it with `+`).
2. Open the color painting tool (or seam/support painting, or Cut) on another object.
3. Click the row of the object with two instances in the object list.
4. The app crashes.

## Root cause

Selecting the row selects every instance of the object. The gizmo data is updated once with that selection, before the open tool is closed for it. `ObjectClipper::on_update()` then calls `mo->instance_bounding_box(get_active_instance())`, but with several instances selected no instance is the active one and `get_active_instance()` returns -1, so it reads an instance that doesn't exist.

## Fix

`ObjectClipper::on_update()` updates `m_active_inst_bb_radius` only when there is an active instance and otherwise keeps the previous radius, as `InstancesHider` already does. The tool closes right after, so the kept radius is not used to draw anything.

OrcaSlicer fixed the same crash the same way in OrcaSlicer/OrcaSlicer@10d655725 (OrcaSlicer#18545). The fix is adapted from that commit.

## Testing

Not built yet. The change is a check on the instance index before it is used.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
