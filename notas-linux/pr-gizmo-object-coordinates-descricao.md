# Description

## Summary

The Move and Rotate gizmos always follow the world axes, even for an object or part rotated 45 degrees, so there is no way to slide or turn it along its own axes. This PR adds an "Object coordinates" checkbox to the Move and Rotate windows that orients both gizmos along the selected object's or part's axes.

Four files change: `GLGizmoMove.cpp/.hpp` and `GizmoObjectManipulation.cpp/.hpp`.

## Background

Most of what this needs came from PrusaSlicer and is already in the code: `Selection::get_bounding_box_in_current_reference_system()`, the Rotate gizmo's orientation, and dragging in Instance and Local space in both gizmos. But `GizmoObjectManipulation::get_coordinates_type()` returned `m_coordinates_type`, which the panel sets back to World on every update, and nothing offered another choice.

## Change

- `GizmoObjectManipulation`: an "Object coordinates" checkbox, with a tooltip, in the Move and Rotate windows. Its state is saved in the app config (`gizmo_object_coordinates`). While it is checked and Move or Rotate is open, `get_coordinates_type()` returns Instance for one whole object and Local for one part. The gizmo handles, the selection box and the dragging then follow that object's or part's axes. In every other case, including several objects or the prime tower, it stays World.
- `GLGizmoMove3D::on_render()`: the arrows are placed in the current reference system (`get_bounding_box_in_current_reference_system()`) and turned to it through the grabbers' matrix. With World coordinates they are where they were: just outside the bounding box, on the world axes.
- The numeric position and rotation fields don't change: they still use `m_coordinates_type`, in world coordinates.

Unchecked, which is the default, nothing changes.

## Testing

Tested on Linux (Fedora, GNOME on Wayland, Flatpak) with a build that also has #706: moving and rotating an object and a part turned 45 degrees, with the option on and off. This branch leaves out the #706 grabber distance, so it can be merged on its own. If #706 is merged first, its `grabber_len()` applies to `local_center[i]` in `on_render()`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
