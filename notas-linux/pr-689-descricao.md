# Description

## Summary

The Undo / Redo stack leaks the data of every mutable-object snapshot it drops to stay under its memory limit. The leak is not specific to painting, but painting makes it large: every stroke stores a snapshot of the painted volume's `FacetsAnnotation`, 8–21 MB each on a 2.2M-triangle model. Once the stack reaches its 1 GB limit, each stroke "releases" an old snapshot that is never freed, and the process grows without bound. It grew to 11.6 GB (RAM + swap) in one painting session on Linux, where the system's OOM killer closed it. This PR frees that data.

One file is changed: `src/slic3r/Utils/UndoRedo.cpp` (+12 / −1), the move assignment of `MutableHistoryInterval`. It is platform-independent.

## Root cause

`MutableHistoryInterval` holds its serialized snapshot in a manually reference-counted buffer (`Data* m_data`). Its destructor releases it, but its move assignment did not release the buffer the target already held:

```cpp
MutableHistoryInterval& operator=(MutableHistoryInterval&& rhs) {
    m_interval = rhs.m_interval; m_data = rhs.m_data; rhs.m_data = nullptr; return *this; }
```

When the stack is over its limit, `StackImpl::release_least_recently_used()` calls `ObjectHistory::release_before_timestamp()` / `release_between_timestamps()`. These remove intervals from the front or the middle of `m_history` with `std::vector::erase()`. `erase()` move-assigns the following intervals over the removed ones and destroys only the moved-from elements at the end, whose `m_data` is already `nullptr`. So the removed snapshots' buffers were overwritten without being freed.

`memsize()` no longer counts those intervals, so the stack reports that it is at its limit (1 GB) while the process keeps growing.

## Fix

Release the held buffer, respecting its reference count, before taking the other interval's:

```cpp
MutableHistoryInterval& operator=(MutableHistoryInterval&& rhs) {
    if (this != &rhs) {
        if (m_data != nullptr && -- m_data->refcnt == 0)
            delete[] (char*)m_data;
        m_interval = rhs.m_interval;
        m_data     = rhs.m_data;
        rhs.m_data = nullptr;
    }
    return *this;
}
```

## Evidence and testing

Tested on Fedora 45, GNOME 50, Flatpak, on the 7.3.3 sources. `UndoRedo.cpp` is identical on the current `master`.

Memory was measured with a small `LD_PRELOAD` allocation tracer, which logs every allocation of 1 MiB or more with its call stack, and its free. That gives the allocations still alive at any time, grouped by call site. Each session painted a 2.24M-triangle model with the color painting gizmo.

- **Before:** after about 25 minutes of painting, 1.99 GB in 184 blocks were alive under `MutableObjectHistory<FacetsAnnotation>::save()`, twice the limit, and still growing. After closing the app, 199 of those snapshots (2.2 GB) were still allocated: nothing referenced them any more. In an earlier session, `UndoRedo::Stack::memsize()`, read from the running process with gdb, stayed at about 1017 MB (the limit) while the process grew past 9 GB; the system's OOM killer (earlyoom) closed the app twice that day.
- **After:** in a session of the same kind, 220 paint snapshots (4.9 GB in total) were created. 176 of them (3.9 GB) were freed when the stack went over its limit, and 44 (1.0 GB, the limit) stayed in the history. Process memory levelled off at about 3.6 GB instead of growing.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
