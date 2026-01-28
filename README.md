# ExClick

**ExClick** is a Blender 4.2+ extension designed to automate the workflow of preparing and exporting static meshes for Game Engines like **Unreal Engine 5** and **Unity**.

It handles the tedious tasks: fixing pivots, resetting transforms, checking for bad topology, and batch exporting.

## Features

### 🛠 Preparation & Cleanup
- **One-Click Prep:** Automatically applies transforms, resets rotation, and moves objects to world origin.
- **Fix Orientation:** Rotates objects to match Game Engine standards (Forward -Z, Up Y).
- **Smart Pivot:** Calculates the exact bottom-center of the mesh (even for rotated objects) and sets the Origin there.
- **Renaming:** Auto-adds prefixes (e.g., `SM_`) to objects.

### 🔍 Validation
- **Mesh Check:** Scans for N-gons (>4 verts) and Zero-Area faces.
- **Visual Debugging:** Creates visual "spikes" pointing to problematic geometry so you can find them easily.
- **Cleanup:** One button to remove visualization spikes after fixing.

### 📦 Export
- **Batch Export:** Save every selected object as a separate `.fbx` file.
- **Single Export:** Merge selected objects into one `.fbx`.
- **Collection Folders:** Automatically create subfolders based on the object's collection name.
- **Triangulation:** Optional triangulation during export to ensure consistent shading in-engine.

## Installation

1. Download the `.zip` file from the Releases page.
2. Open Blender 4.2+.
3. Go to **Edit -> Preferences -> Get Extensions**.
4. Click the arrow in the top-right corner -> **Install from Disk...**
5. Select the downloaded `.zip` file.

## Usage

The tool is located in the **N-Panel (Sidebar) -> ExClick** tab.

1. Select your mesh objects.
2. Adjust settings (Prefix, Rotation, etc.).
3. Click **Prepare for Export**.
4. Click **Validate Mesh** to ensure geometry is clean.
5. Select an export path and click **Export FBX**.

## Requirements

- Blender 4.2 or higher.

## License

GPL-3.0