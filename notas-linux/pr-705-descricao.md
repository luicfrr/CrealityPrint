# Description

## Summary

The numeric fields drawn with ImGui only accept `.` as the decimal point. These include the move, rotate, scale and size fields of the object manipulation gizmo. Many keyboard layouts, such as pt-BR and de-DE, have a numeric keypad whose decimal key types `,`. With those layouts the keypad cannot be used to enter a fraction: the `,` is dropped and `12,5` becomes `125`. This PR accepts `,` as well and turns it into the decimal point.

One file is changed: `src/imgui/imgui_widgets.cpp` (+6), `InputTextFilterCharacter()`. It is platform-independent.

## Root cause

`ImGui::InputDouble()` / `InputFloat()` / `InputScalar()` filter the typed characters with `ImGuiInputTextFlags_CharsScientific` or `ImGuiInputTextFlags_CharsDecimal`. The bundled Dear ImGui (1.83) allows the digits, `+ - * /`, `e E` and only one decimal point: `localeconv()->decimal_point`. CrealityPrint keeps `LC_NUMERIC` at "C", so that is always `.` and any `,` is rejected.

## Fix

In the numeric filters, turn both `.` and `,` into the locale decimal point before checking the character:

```cpp
if (flags & (ImGuiInputTextFlags_CharsDecimal | ImGuiInputTextFlags_CharsScientific))
    if (c == '.' || c == ',')
        *p_char = c = c_decimal_point;
```

Later Dear ImGui releases do the same in this filter. Text pasted from the clipboard goes through the same filter, so `12,5` can be pasted too. Fields that are not numeric are not affected.

## Testing

Built on Fedora 45, GNOME 50, Flatpak, with a pt-BR keyboard layout, on the 7.3.4 sources. `imgui_widgets.cpp` is identical on the current `master`. Before, the keypad's decimal key did nothing in the gizmo fields. With this change, a value typed with the keypad's `,` in the gizmo fields is accepted as a decimal number.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
