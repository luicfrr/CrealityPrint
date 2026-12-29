# Description

## Summary

On Linux, after an object with several parts (for example a pasted one) is dragged from outside the plate back onto it, its parts can no longer be selected in the object list. This PR re-adds the object's children when it moves to another plate node.

One file changes: `src/slic3r/GUI/ObjectDataViewModel.cpp` (+4).

## Root cause

`ObjectDataViewModel::ReparentObject()` moves the object node to the new plate node with `ItemDeleted()` and then `ItemAdded()`. On GTK, `wxDataViewCtrl` drops the object's children with the deleted row and re-adds only the object row. The ImGui object list still draws the parts, since it reads them from the model, but selecting one goes through the `wxDataViewCtrl`, which no longer has them.

## Fix

`ReparentObject()` calls `AddAllChildren()` for the object after `ItemAdded()`, as `ReorganizeChildren()` and `ReorganizeObjects()` already do for the same GTK behavior.

## Testing

Tested on Linux (Fedora, GNOME on Wayland, Flatpak): after pasting an object with several parts, dragging it off the plate and back onto it, each part can be selected again in the object list.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
