# Description

## Summary

Slicing can crash, with a corrupted heap, when a print has a raft, infill combination is on, and the first object layer is already as tall as the nozzle diameter. `PrintObject::combine_infill()` then writes before the start of a vector. This PR skips that write.

## Root cause

`combine_infill()` builds `combine`, one entry per object layer, and skips the first print layer with `layer->id() == 0`. Above a raft, the first object layer is not the first print layer: it has `id() > 0` but `layer_idx == 0`. If its height alone reaches the nozzle diameter, the loop runs `combine[layer_idx - 1] = num_layers` with `layer_idx == 0`, writing `combine[-1]`. Without a raft the first object layer is the skipped one, so this can't happen.

## Fix

The entry for the lower layer is written only when `layer_idx > 0`. When the first object layer above a raft is the one that reaches the limit, there is nothing below it to combine, so nothing else changes. How layers are combined is the same with or without a raft.

OrcaSlicer fixed the same crash the same way in OrcaSlicer/OrcaSlicer@2d431a960 (OrcaSlicer#18279). The fix is adapted from that commit.

## Testing

Not built yet. The change is a bounds check before the write.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
