# Description

## Summary

On Linux the app can crash while closing: wxGTK sends an "editing done" event to the object list while it is being destroyed, and the handler then uses the destroyed object list and Plater. This PR unbinds that handler at the start of `~ObjectList()`.

## Root cause

`ObjectList` binds `wxEVT_DATAVIEW_ITEM_EDITING_DONE` to `ObjectList::OnEditingDone()`. wxGTK's `~wxDataViewCtrl()`, which runs after `~ObjectList()`, calls `CancelEditing()` on the renderer of the column under the mouse cursor. That sends `EDITING_DONE` whether or not an editor is open, so `OnEditingDone()` runs on an `ObjectList` that is already destroyed and, when the app closes, after the Plater that owns it.

## Fix

`~ObjectList()` unbinds `OnEditingDone()` first. Nothing else changes: while the object list exists, the handler runs as before.

OrcaSlicer fixed the same crash the same way in OrcaSlicer/OrcaSlicer@9d208fe9e (OrcaSlicer#18370, for OrcaSlicer#15925). This code came to CrealityPrint from there, and the fix is adapted from that commit.

## Testing

Not built yet. It is a single `Unbind()` call matching the `Bind()` in the constructor.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
