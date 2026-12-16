# Description

## Summary

On Linux with dark mode, the object settings' **Height Range** editors (the two boxes of a height range modifier, "Height Range [min] to [max] mm") were invisible. Neither the boxes nor their values showed on the dark sidebar, although they still took input. The row also looked different from the other inputs: taller boxes, an outline down the sides and no room below. This PR draws these two editors like the sidebar's other input boxes on GTK.

It also removes the empty area that appeared below the row on every platform: the panel holding the editors kept the height it was given when it also held the object list.

Two files are changed:

- `src/slic3r/GUI/GUI_ObjectLayers.cpp` (+43 lines, all under `#ifdef __WXGTK__`): the editors' look. Windows and macOS are unchanged.
- `src/slic3r/GUI/Plater.cpp` (+3/−2): the panel's height, on all platforms.

## Symptom

1. Enable dark mode (Preferences, as now available on Linux).
2. Add a height range modifier to an object and select the range in the object list.
3. In the right panel, the row reads "Height Range … to … mm", but the two boxes and their values (for example `1.08` and `100`) are not visible. Clicking where they are and typing still works.
4. Below the row, a large empty area separates it from the Process settings (on every platform).

## Root cause

The two editors are plain `wxTextCtrl`s (`LayerRangeEditor`). On GTK they are `GtkEntry`s, and their colours come from the GTK theme. With the dark theme, that is the panel's own background (`#2D2D2D`) and white text. The constructor then calls `GUI_App::UpdateDarkUI()`, which maps every colour through the dark-mode table, and that table maps `#FFFFFF` as a window background to `#4B4B4D`. The result is grey text on a box the same colour as the panel. This is the same mechanism as the flushing dialog's Multiplier box fixed in #661.

The rest of the row also came from GTK defaults:

- The theme's entries are 34 px tall plus padding, taller than the sidebar's `TextInput` boxes (the borderless inner entry plus 8 DIP, 31 px here).
- The `ConfigOptionsGroup` that `ObjectLayers` uses has a static box, which on GTK is a `GtkFrame` and draws a full outline around the row.
- `ObjectLayers` adds the row with left and right borders only, so the boxes touch the frame's bottom line.

The empty area below the row comes from the sidebar's layout. `Sidebar::Sidebar()` puts `ObjectLayers` in `sizer_params`, which was created for the object list as well: it has a minimum height of 200 DIP and is added to the sidebar with proportion 2, against 3 for the process settings. The object list is now drawn in the 3D scene and the list control that used to go there stays hidden, so `sizer_params` holds only the Height Range row. Whenever that row is shown, the sizer still takes at least 200 DIP and two fifths of the free height, and the rest of it stays empty.

## Fix

`src/slic3r/GUI/GUI_ObjectLayers.cpp`, GTK only:

- **Colours:** after `UpdateDarkUI()`, `LayerRangeEditor` sets the input colours the sidebar's other boxes use. In dark mode that is `#4B4B4D` with `#EFEFF0` text, i.e. `darkModeColorFor(#FFFFFF)` and `darkModeColorFor(#262E30)`; in light mode, white with `#262E30` text.
- **Box:** a GTK CSS provider on the entry draws it like `TextInput`: a 1 px border in the input border colour (`#DBDBDB`, `#6C6C70` in dark mode), 4 px radius, and green (`#15BF59`) while hovered or focused. It also sets `min-height: 0; padding: 6px 8px`, which gives the `TextInput` height. The best size is invalidated and the minimum height re-set afterwards, because it was measured with the theme's style when the control was created.
- **Row:** a CSS provider on the group's `GtkFrame` removes its left and right borders, keeping the top and bottom lines as separators like the other sidebar sections. The row gets 5 px above and below.

`src/slic3r/GUI/Plater.cpp`, all platforms:

- **Empty area:** `sizer_params` no longer has the 200 DIP minimum height and is added with proportion 0, so it takes the height of the rows it shows (one range, or every range when the object's "Layers" item is selected) and the process settings start right below. When the Height Range editor is hidden, the sizer has no visible items and takes no space, as before.

## Testing

Tested on Fedora 45, GNOME 50, Wayland, Flatpak (GNOME 50 runtime), on the 7.3.3 sources. `GUI_ObjectLayers.cpp` is identical on the current `master`.

- The row was first reproduced headless: a small program built against the app's wxWidgets 3.3 and runtime builds the same static box, grid and `wxTextCtrl`, applies the same `UpdateDarkUI()` colour pass, and renders to PNG through GTK's Broadway backend. Before the change, the values were nearly invisible on the dark panel (grey `#4B4B4D` text). After it, the boxes and values were visible in dark and light mode, at 31 px, the `TextInput` height.
- The empty-area change is not yet verified in the app: with a range selected, the process settings should start right below the row; with the "Layers" item selected, every range row should show.
- In the app, in dark mode: the two boxes look like the "Layer height" / "Sparse infill density" boxes below them (border, radius, height, green border when focused). The values show and can be edited, and the row has no side outline and has room above and below.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
