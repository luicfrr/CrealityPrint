# Description

## Summary

On Linux (GTK), the flow rate calibration "Pass 2" dialog does not show its Confirm and Cancel buttons. Its 3×3 grid of options fills the dialog, and the buttons are below the visible area. The dialog cannot be resized, so there is no way to confirm the choice. This PR lets the dialog grow to its content on GTK.

One file is changed: `src/slic3r/GUI/calib_dlg.cpp` (+22), `High_Flowrate_Dlg`. Windows and macOS keep their current fixed size.

## Root cause

The constructor fixes the dialog's size:

```cpp
this->SetSize(wxSize(FromDIP(559), FromDIP(507)));
this->SetMinSize(wxSize(FromDIP(559), FromDIP(507)));
this->SetMaxSize(wxSize(FromDIP(559), FromDIP(507)));
```

On GTK, the title bar takes part of those 507 DIP, and the content (text, three rows of 115 DIP image buttons, then the buttons) needs more than what is left. The buttons are laid out below the bottom edge.

Removing the height cap is not enough. With client-side decorations (GNOME on Wayland), GTK only knows the real height of the title bar once the dialog is on screen. The `Fit()` in the constructor still leaves the client area about one title bar too short.

## Fix

On GTK only:

- Fix only the width (559 DIP) and leave the height free.
- Add a 20 DIP margin below the buttons, which otherwise touch the bottom edge.
- When the dialog is shown, compare its client size with the sizer's minimum size and grow it if it is smaller. This runs through `CallAfter()` from `wxEVT_SHOW`, so it also applies when `MainFrame` shows the same dialog again.

## Testing

Built on Fedora 45, GNOME 50 (Wayland), Flatpak, on the 7.3.3 sources. `calib_dlg.cpp` is identical on the current `master` in this part. Before, the dialog showed the nine options and no buttons. With only the height cap removed, it was still about a title bar too short, and only the top of the buttons showed at the bottom edge. With this change, Calibration → Flow rate → Pass 2 opens with both buttons fully visible in dark mode. The change compiles only on GTK, so it was not built on Windows or macOS.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
