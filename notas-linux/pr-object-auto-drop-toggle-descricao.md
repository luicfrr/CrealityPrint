# Description

## Summary

"Split to objects" offers to turn Auto-Drop off so the parts keep their Z positions, but nothing can turn it back on afterwards: the objects, their copies and the saved 3MF keep floating where they were. This PR adds a checkable "Auto-Drop" item to the object context menu.

Four files change: `GUI_Factories.cpp/.hpp` and `GUI_ObjectList.cpp/.hpp` (+69).

## Change

- `MenuFactory::append_menu_item_auto_drop()`: a checkable "Auto-Drop" item below "Printable" in the object menu, with a help text. Its check mark follows `ObjectList::get_auto_drop_state()`.
- `ObjectList::get_auto_drop_state()`: whether every instance of the selected objects has `auto_drop` on.
- `ObjectList::toggle_auto_drop_state()`: sets `auto_drop` on all instances of the selected objects to the opposite state, in one undo snapshot. Turning it on also puts the objects back on the bed (`ensure_on_bed()`), as they would have been after their last move.

## Testing

Tested on Linux (Fedora, GNOME on Wayland, Flatpak): after "Split to objects" with Auto-Drop turned off, the new item shows unchecked; checking it drops the objects to the bed, and undo restores them.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
