# GrayToRGB

GrayToRGB is a Windows desktop application for texture workflows. It provides a simple GUI for turning grayscale images into RGB textures, with drag-and-drop interaction designed for fast asset processing.

In addition to RGB composition, the app also includes an asset pool, AO generation from height maps, RGB channel splitting from color images, and batch-friendly export helpers.

## Features

- Convert three grayscale images into a single RGB image
- Drag and drop images directly into `R`, `G`, and `B` slots
- Manage imported and generated images in an asset pool
- Generate AO maps from height maps
- Split color images into grayscale `R / G / B` channel assets
- Preview composition results in real time
- Export a single result or process grouped assets in batches
- Save generated assets back to disk from the GUI
- Switch between light and dark themes

## Installation

### Requirements

- Windows is the currently supported platform
- Windows 11 recommended
- Python 3.14 or newer
- `pip`

### Install Dependencies

```powershell
pip install -r requirements.txt
```

### Development and Packaging Tools

If you want to run tests or build the `.exe`, install the development dependencies too:

```powershell
pip install -r requirements-dev.txt
```

## Usage

### Run From Source

```powershell
python .\graytorgb\main.py
```

### Basic Workflow

1. Import images into the asset pool using the file picker or drag and drop.
2. Drag images from the asset pool into the `R`, `G`, and `B` composition slots.
3. Review the live preview once all three channels are assigned.
4. Save the composed image or export grouped results.

### Additional Workflows

- Right-click an asset to save it, delete it, or open its file location.
- Generate an AO map from a selected height map and reuse it immediately in the asset pool.
- Split a color image into `R / G / B` grayscale channels and drag the results into the composition area.

## Project Structure

```text
GrayToRGB/
├── README.md
├── LICENSE
├── CHANGELOG.md
├── requirements.txt
├── docs/
│   ├── README.md
│   ├── current-state.md
│   ├── design.md
│   └── release-notes/
├── graytorgb/
│   ├── main.py
│   ├── gui.py
│   ├── image_processor.py
│   ├── drag_drop.py
│   ├── runtime.py
│   ├── runtime_assets/
│   ├── tests/
│   └── GrayToRGB.spec
└── .gitignore
```

### Important Files

- `graytorgb/main.py`: application entry point
- `graytorgb/gui.py`: GUI layout and user interaction logic
- `graytorgb/image_processor.py`: image processing algorithms
- `graytorgb/drag_drop.py`: drag-and-drop helpers
- `graytorgb/runtime.py`: packaged runtime configuration for Tcl/Tk and `tkdnd`
- `graytorgb/GrayToRGB.spec`: PyInstaller build configuration

## Build Executable

To generate a standalone Windows executable:

```powershell
pyinstaller --clean .\graytorgb\GrayToRGB.spec
```

After a successful build, the executable will be generated under:

```text
dist/GrayToRGB.exe
```

For public distribution, it is recommended to publish the `.exe` through GitHub Releases instead of committing it to the repository.

## Examples

Example screenshots and sample workflows can be added here.

Suggested future additions:

- GUI screenshots
- Example grayscale-to-RGB workflow
- Example AO generation workflow
- Example asset pool right-click actions

## Documentation

- [Current State](./docs/current-state.md)
- [Design Document](./docs/design.md)
- [Release Notes](./docs/release-notes/v1.0.0.md)
- [Changelog](./CHANGELOG.md)

## Open Source

GrayToRGB is released as an open source project under the [MIT License](./LICENSE).

You are welcome to:

- use the project
- study the code
- modify it for your own workflow
- contribute improvements
- share fixes and enhancements

If you plan to publish releases, keep source code in the repository and distribute packaged binaries through GitHub Releases.
