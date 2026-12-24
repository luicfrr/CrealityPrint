# Description

## Summary

On a large object seen up close, the grabbers of the Move and Cut gizmos are off screen:

- **Move:** the X, Y and Z arrows sit just outside the selection's bounding box. On a tall model, zooming in on its base puts the Z arrow far above the top of the view, so the object cannot be dragged up while looking at the base.
- **Cut:** the plane's grabber stands half the object's radius above the cut plane, which is over 100 mm on a 400 mm tall model. Zooming in on a cut at the model's waist leaves the grabber at its head, off screen.

This PR caps both distances to a fraction of the viewport, so the grabbers come closer to the object as the camera zooms in. When the whole object is in view, they stay where they are now.

Three files are changed, all platform-independent: `src/slic3r/GUI/Gizmos/GLGizmoMove.cpp` (+11 / −3), `GLGizmoCut.cpp` (+34 / −7) and `GLGizmoCut.hpp` (+2).

## Root cause

`GLGizmoMove3D::on_render()` places each grabber at `box.max + 20 px` along its axis. The 20 px are converted with the camera zoom, but the bounding box part is in world units, so it does not shrink when zooming in.

`GLGizmoCut3D::update_bb()` sets `m_grabber_connection_len = 0.5 * m_radius`. The original `std::min<double>(0.75 * m_radius, 35.0)` is left in a comment. The length depends only on the object's size.

The grabbers themselves already keep a constant size on screen (`ENABLE_FIXED_GRABBER`, `32 * INV_ZOOM`). Only their distance from the object grows.

## Fix

- **Move:** the distance from the box center to each grabber is still half the box size plus 20 px. It is now capped at 35% of the viewport's smaller side, converted to world units with `INV_ZOOM`, and never goes below the 20 px offset.
- **Cut:** a new `update_grabber_connection_len()` runs at the start of `on_render()`. It caps the length at 15% of the viewport's smaller side, also converted with `INV_ZOOM`, and keeps `0.5 * m_radius` as the maximum. When the length changes by more than 2%, it updates the grabber radius and snap radii through a new `set_grabber_connection_len()`, the same values `update_bb()` set before. It also resets the rotation circle, scale, snap radii, reference radius and angle arc models so that `init_rendering_items()` rebuilds them. The length is not changed while dragging. The picking raycasters already read `m_grabber_connection_len` every frame.

Dragging is unchanged: the Move gizmo uses only the direction from the box center to the grabber, and the Cut gizmo computes the Z grabber's start position from the current length.

https://github.com/user-attachments/assets/b51caa5a-0155-415b-827e-13d48d96c6bf

## Testing

Built on Fedora 45, GNOME 50, Flatpak, on the 7.3.4 sources. The three files are identical on the current `master`. With a tall statue model (200 mm tall in the Move test, 400 mm in the Cut test):

- Zoomed in on the base with the Move gizmo, the arrows stay on screen and come closer to the center as the camera zooms in.
- Zoomed in on a cut at the waist with the Cut gizmo, the plane grabber stays just above the plane instead of at the model's head.

If the camera is zoomed in so far that the box center (Move) or the cut plane center (Cut) is itself off screen, the grabbers are still off screen, since they start from that point.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

