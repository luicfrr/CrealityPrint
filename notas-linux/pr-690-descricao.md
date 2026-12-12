# Description

## Summary

While the color painting gizmo is open, every update of its render data reserved index buffers for all 256 possible states, each one sized for a third of all the mesh's triangles. Only the few states actually painted get any triangle. On a 2.2M-triangle model that kept about 720 MB allocated while painting, and re-allocated it on every stroke. This PR counts the triangles of each state first and reserves exactly that.

One file is changed: `src/slic3r/GUI/Gizmos/GLGizmoPainterBase.cpp` (+12 / −3), `TriangleSelectorPatch::update_triangles_per_type()`. It is platform-independent.

## Root cause

```cpp
m_triangle_patches.resize((int)EnforcerBlockerType::ExtruderMax + 1);   // ExtruderMax = 255
for (int i = 0; i < m_triangle_patches.size(); i++) {
    ...
    patch.triangle_indices.reserve(m_triangles.size() / 3);             // for every one of the 256 states
}
```

`m_triangles` holds every triangle of the selector, including the ones created by splitting, so it grows as the user paints finer detail. Each update therefore reserved `256 × m_triangles.size() / 3` ints. `finalize_triangle_indices()` then `clear()`s the vectors after uploading them, which keeps their capacity until the next update. The vertex buffers, meanwhile, were grown with `emplace_back()` from empty, reallocating and copying repeatedly.

## Fix

Count the valid leaf triangles of each state in a first pass. Then reserve exactly `3 × count` indices and `9 × count` vertex floats (18 with the wireframe attributes) per state. The rest of the function is unchanged.

## Testing

Tested on Fedora 45, GNOME 50, Flatpak, on the 7.3.3 sources. The file is identical on the current `master`.

With an `LD_PRELOAD` tracer of allocations of 1 MiB or more, while painting a 2.24M-triangle model:

- **Before:** 722 MB in 253 blocks were alive under `TriangleSelectorPatch::update_triangles_per_type()`, one reservation per unused state.
- **After:** that call site no longer appears among the live allocations of 1 MiB or more. Painting with four colors worked and rendered normally over a 30-minute session. The wireframe path (18 floats per triangle) was not exercised separately.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
