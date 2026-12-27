# Description

## Summary

With the right sidebar collapsed, the process category toolbar (Quality, Strength, Speed, ...) is no longer drawn, but it still reacts to the mouse at its old position. Hovering that empty spot of the 3D scene shows the category tooltips, and clicks there go to the hidden toolbar instead of the scene. With a painting gizmo open, the brush can't paint there. This PR disables the toolbar while the sidebar is collapsed.

## Symptom

1. Collapse the right sidebar (the arrow at the right end of the top toolbar).
2. Move the mouse over the right edge of the 3D scene, where the process toolbar was.
3. "Quality", "Strength", "Speed" and the other category tooltips appear over the empty scene, also while color painting.

## Root cause

`GLCanvas3D::_render_process_toolbar()` returns early while `plater.is_sidebar_collapsed()`, so the toolbar keeps the position it last had. But `_check_and_update_toolbar_icon_scale()` enables it from the docking state alone, and `ProcessBar::GLToolbar::on_mouse()` and `get_tooltip()` only check `m_enabled`. The undrawn toolbar keeps updating its hover state, shows tooltips and captures clicks.

## Fix

- `GLCanvas3D.cpp`: in `_check_and_update_toolbar_icon_scale()`, which runs before the toolbars are drawn on each frame, the process toolbar is enabled only while the sidebar is not collapsed. Then `on_mouse()` ignores the mouse and `render()` draws nothing, as before.
- `GLToolbarProcess.cpp`: `get_tooltip()` returns no tooltip while the toolbar is disabled. An item keeps the hover state it had when the toolbar was disabled, so without this the last hovered category's tooltip could still be shown.

Nothing changes while the sidebar is shown.

## Testing

Not built yet. Both changes are a few lines and touch only the enabled state and the tooltip of the process toolbar.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
