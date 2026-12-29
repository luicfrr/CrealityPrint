# Description

## Summary

Creality Print has a developer mode that unlocks the locked settings of Creality presets and shows the development settings, but the only way to turn it on is a hidden shortcut in the Preferences dialog. This PR adds a "Developer mode" checkbox to the Preferences that does the same.

Four files change: `Preferences.cpp/.hpp` and `GUI_App.cpp/.hpp` (+50).

## Current behavior

With the Preferences dialog focused, Ctrl+Shift+Alt+K (Cmd+Shift+Ctrl+K on macOS) calls `GUI_App::openDevelopMode()`. It sets `role_type` to Professional and flips `is_factory_mode` through `update_develop_state()`:

- `Tab.cpp` stops locking the Creality preset fields and allows editing single nozzle diameters;
- `OG_CustomCtrl.cpp` shows the type 2 settings of `CrealityUserMode.json` for Creality printers.

Nothing shows that the shortcut worked, and pressing it again turns the mode off. `GUI_App::initDevelopParams()` resets `is_factory_mode` to false on every start.

## Change

- `GUI_App::set_factory_mode(bool)` sets the mode to the given state instead of flipping it. Turning it on also selects the Professional role, as the shortcut does. It does nothing in alpha builds, where `isAlpha()` already enables what the mode enables, like `openDevelopMode()`.
- The general page of the Preferences gets a "Developer mode" checkbox at the end, after "Bypass proxy for LAN printers". It shows `is_factory_mode` and calls `set_factory_mode()` when clicked. Its tooltip says what the mode does and that it is turned off when the app is closed. Alpha builds don't show it.
- While the dialog is open, the checkbox and the Basic/Professional radio buttons follow both the checkbox and the shortcut.

The mode itself doesn't change: it is still reset on every start, and the shortcut still works.

## Testing

Not built yet.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
