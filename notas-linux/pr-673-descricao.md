# Description

## Summary

With CMake 4.x, the dependency build stops while configuring Boost 1.84. Boost.Locale calls `source_group(TREE .../include/boost/locale ...)` with a file list that also holds `include/boost/locale.hpp`, which is outside that tree, and CMake 4 rejects that.

v7.3.4 added `deps/Boost/locale-header-group.patch` for this, but `Boost.cmake` only applied it to Flatpak builds, and the release-261230 sync (1db0d6476cf7d2d79323806cea806fb04f306c6b) removed the patch altogether, so now no platform gets it. This PR brings the patch back (v7.3.4's file, unchanged) and applies it on every platform in `deps/Boost/Boost.cmake`.

## Symptom

A dependency build with CMake 4.x (Linux, including this repository's Flatpak, whose GNOME 50 SDK ships CMake 4, or macOS and Windows with a current CMake) fails at the Boost configure step:

```
CMake Error at libs/locale/CMakeLists.txt:231 (source_group):
  source_group
  ".../dep_Boost-prefix/src/dep_Boost/libs/locale/include/boost/locale"
  is not a prefix of file
  ".../dep_Boost-prefix/src/dep_Boost/libs/locale/include/boost/locale.hpp"

-- Configuring incomplete, errors occurred!
```

## Root cause

`libs/locale/CMakeLists.txt` in Boost 1.84:

```cmake
set(sources_inc ${sources})
list(FILTER sources_inc EXCLUDE REGEX "^src/")
source_group(TREE "${CMAKE_CURRENT_SOURCE_DIR}/src/boost/locale" PREFIX "sources" FILES ${sources_src})
source_group(TREE "${CMAKE_CURRENT_SOURCE_DIR}/include/boost/locale" PREFIX "headers" FILES ${sources_inc})   # line 231
source_group("headers" FILES "include/boost/locale.hpp")
```

`sources_inc` keeps `include/boost/locale.hpp`, which is not under `include/boost/locale/`, and CMake 4 errors on a `source_group(TREE ...)` file outside the tree. `locale-header-group.patch` widens that tree to `include/boost`.

In v7.3.4 the patch ran only under `elseif (FLATPAK)`, and since the release-261230 sync it doesn't run at all. Also, in v7.3.4 `git apply` run inside a directory that belongs to another git work tree applies paths relative to that work tree's root, so when the deps are built inside a CrealityPrint checkout (`deps/build/...`) it prints `Skipped patch 'libs/locale/CMakeLists.txt'`, exits with 0, and leaves the file as it was.

## Fix

In `deps/Boost/Boost.cmake`:

- `deps/Boost/locale-header-group.patch` is back, unchanged from v7.3.4.
- The Boost `PATCH_COMMAND` is now `git init && git apply locale-header-group.patch` on every platform. `git init` makes the Boost source its own work tree, as the Assimp, TBB, ImatiSTL and other deps already do before their patches.
- On macOS the existing zstd patch runs after it, as a second `COMMAND` of the same `PATCH_COMMAND`, and `DEPENDS dep_zstd` is kept.
- The new MSVC options (`_boost_msvc_args`) from the release-261230 sync are kept as they are.

The patch only changes how the Boost.Locale headers are grouped in IDE projects, not what is compiled.

## Testing

- An `ExternalProject_Add` with this `PATCH_COMMAND`, fed a tarball laid out like `boost-1.84.0.tar.gz` with Boost 1.84's `libs/locale/CMakeLists.txt`, built inside another git repository: the patch was applied (`Applied patch libs/locale/CMakeLists.txt cleanly`, line 231 now uses `include/boost`) and the second `COMMAND` ran. With v7.3.4's command (no `git init`) in the same setup, `git apply` printed `Skipped patch` and the file was unchanged.
- **Linux (Flatpak):** the earlier version of this PR, which inserted a `list(FILTER ...)` with its own CMake script, was checked with a full dependency and app build inside the Flathub GNOME 50 SDK with CMake 4.5.0 (LLVM 21). This version has not had a full build yet.
- **macOS and Windows:** not built here. On macOS the zstd patch command is unchanged and runs as the second command.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
