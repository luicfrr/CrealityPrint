# Description

## Summary

On Linux with dark mode, the object settings' **Height Range** editors (the two boxes of a height range modifier, "Height Range [min] to [max] mm") were invisible. Neither the boxes nor their values showed on the dark sidebar, although they still took input. The row also looked different from the other inputs: taller boxes, an outline down the sides and no room below. This PR draws these two editors like the sidebar's other input boxes on GTK.

One file is changed: `src/slic3r/GUI/GUI_ObjectLayers.cpp` (+43 lines, all under `#ifdef __WXGTK__`). Windows and macOS are unchanged.

## Symptom

1. Enable dark mode (Preferences, as now available on Linux).
2. Add a height range modifier to an object and select the range in the object list.
3. In the right panel, the row reads "Height Range … to … mm", but the two boxes and their values (for example `1.08` and `100`) are not visible. Clicking where they are and typing still works.

## Root cause

The two editors are plain `wxTextCtrl`s (`LayerRangeEditor`). On GTK they are `GtkEntry`s, and their colours come from the GTK theme. With the dark theme, that is the panel's own background (`#2D2D2D`) and white text. The constructor then calls `GUI_App::UpdateDarkUI()`, which maps every colour through the dark-mode table, and that table maps `#FFFFFF` as a window background to `#4B4B4D`. The result is grey text on a box the same colour as the panel. This is the same mechanism as the flushing dialog's Multiplier box fixed in #661.

The rest of the row also came from GTK defaults:

- The theme's entries are 34 px tall plus padding, taller than the sidebar's `TextInput` boxes (the borderless inner entry plus 8 DIP, 31 px here).
- The `ConfigOptionsGroup` that `ObjectLayers` uses has a static box, which on GTK is a `GtkFrame` and draws a full outline around the row.
- `ObjectLayers` adds the row with left and right borders only, so the boxes touch the frame's bottom line.

## Fix

`src/slic3r/GUI/GUI_ObjectLayers.cpp`, GTK only:

- **Colours:** after `UpdateDarkUI()`, `LayerRangeEditor` sets the input colours the sidebar's other boxes use. In dark mode that is `#4B4B4D` with `#EFEFF0` text, i.e. `darkModeColorFor(#FFFFFF)` and `darkModeColorFor(#262E30)`; in light mode, white with `#262E30` text.
- **Box:** a GTK CSS provider on the entry draws it like `TextInput`: a 1 px border in the input border colour (`#DBDBDB`, `#6C6C70` in dark mode), 4 px radius, and green (`#15BF59`) while hovered or focused. It also sets `min-height: 0; padding: 6px 8px`, which gives the `TextInput` height. The best size is invalidated and the minimum height re-set afterwards, because it was measured with the theme's style when the control was created.
- **Row:** a CSS provider on the group's `GtkFrame` removes its left and right borders, keeping the top and bottom lines as separators like the other sidebar sections. The row gets 5 px above and below.

## Testing

Tested on Fedora 45, GNOME 50, Wayland, Flatpak (GNOME 50 runtime), on the 7.3.3 sources. `GUI_ObjectLayers.cpp` is identical on the current `master`.

- The row was first reproduced headless: a small program built against the app's wxWidgets 3.3 and runtime builds the same static box, grid and `wxTextCtrl`, applies the same `UpdateDarkUI()` colour pass, and renders to PNG through GTK's Broadway backend. Before the change, the values were nearly invisible on the dark panel (grey `#4B4B4D` text). After it, the boxes and values were visible in dark and light mode, at 31 px, the `TextInput` height.
- In the app, in dark mode: the two boxes look like the "Layer height" / "Sparse infill density" boxes below them (border, radius, height, green border when focused). The values show and can be edited, and the row has no side outline and has room above and below.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
