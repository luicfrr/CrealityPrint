# Description

## Summary

On Linux (GTK), the calibration dialogs cut off their bottom rows. The PA Calibration dialog shows "Start PA", "End PA" and "PA step", but not the bed temperature row or the OK button. The Max volumetric speed test shows its three values but not the OK button. The dialogs cannot be resized, so there is no way to reach them. The cause is the fixed maximum height each dialog sets. This PR keeps only the width cap on GTK and lets the dialogs fit their content.

One file is changed: `src/slic3r/GUI/calib_dlg.cpp` (+27 / −14). Windows and macOS keep their current size limits.

## Root cause

Thirteen calibration dialogs in `calib_dlg.cpp` (`PA_Calibration`, `Temp_Calibration`, `MaxVolumetricSpeed_Test`, `VFA_Test`, `Retraction_Test`, `Retraction_Speed`, `Limit_Speed`, `Speed_Tower`, `Jitter_Speed`, `Fan_Speed`, `Limit_Acceleration`, `Acceleration_Tower`, `Dec_Acceleration`) do, in their constructors:

```cpp
SetMaxSize(wxSize(FromDIP(600), FromDIP(230)));   // height between 230 and 320 DIP depending on the dialog
...
Layout();
Fit();
```

The style is `wxDEFAULT_DIALOG_STYLE`, which has no resize border. The heights fit the Windows controls. GTK's radio buttons, static boxes (`GtkFrame`) and text inputs are taller, so the content needs more than the cap, and `Fit()` stops at the maximum size: the rest is clipped.

## Fix

A small helper, `set_calib_dialog_max_size(dlg, width_dip, height_dip)`, replaces the 13 `SetMaxSize()` calls. On GTK it sets only the width cap (`wxSize(FromDIP(width), wxDefaultCoord)`), so `Fit()` sizes the height to the content. On other platforms it sets the same size as before.

## Testing

Built on Fedora 45, GNOME 50, Flatpak, on the 7.3.3 sources. `calib_dlg.cpp` is identical on the current `master`. The clipping was seen on the PA Calibration and Max volumetric speed test dialogs. With this change, the PA Calibration dialog opens at the height of its content in dark mode. It shows all of its rows (Start PA, End PA, PA step, Hot Plate Template) and the OK button, which were cut off before. The other dialogs use the same helper; the Max volumetric speed test was not re-checked separately.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
