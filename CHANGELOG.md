# Changelog

All notable changes to `GrayToRGB` will be documented in this file.

The current project is still evolving quickly, so this changelog starts from the first releasable desktop version prepared for GitHub distribution.

## [1.0.0] - 2026-03-24

### Added

- Windows desktop app for combining three grayscale images into one RGB image.
- Drag-and-drop assignment into `R`, `G`, and `B` composition slots.
- Real-time RGB preview with dimension validation.
- Asset pool for imported images and generated results.
- Batch grouping and batch export workflow.
- AO generation from height maps with adjustable radius, strength, and invert options.
- RGB channel splitting from imported color images.
- Asset context menu actions:
  - save asset
  - quick save to original folder
  - split RGB channels
  - delete asset
  - open file location
- Save conflict handling with user choice:
  - overwrite
  - auto-number
  - cancel
- Light and dark theme switching with readability-aware styling.
- PyInstaller packaging workflow for standalone Windows `.exe` delivery.

### Changed

- Standardized the repository so packaged `.exe` files are distributed through GitHub Releases instead of being committed to the source repository.
- Consolidated app workflow around a shared asset pool so generated textures can flow back into composition without re-importing.
- Updated project documentation to include a persistent current-state maintenance document.

### Fixed

- Fixed packaged runtime issues around `tkinter`, `Tcl/Tk`, and `tkdnd` loading.
- Fixed drag source event binding so asset tiles can be dragged into RGB slots correctly.
- Fixed repeated-save behavior by adding conflict resolution instead of silent overwrite-only behavior.
