# 🚀 ExClick: One-click export from Blender to UE5, Unity, Godot

**ExClick** is a professional Technical Art toolset designed to automate the tedious process of preparing and exporting assets from Blender to modern Game Engines (Unreal Engine 5, Unity, Godot). 

Built by a Technical Artist for Artists, it ensures every mesh is technically sound and engine-ready with a single click.

---

## 📺 Visual Guide

| 🛠 Smart Preparation | 🔍 Mesh Validation |
| :--- | :--- |
| ![Smart Prep Demo](https://github.com/user-attachments/assets/18ad94d5-d4ae-4fd4-8f2e-0d40ab32cc8c) | ![Validation Demo](https://github.com/user-attachments/assets/6ddfc6ad-8169-489b-a868-5ea2d8e8f630) |
| *Auto-apply transforms, center objects, and add prefixes.* | *Find N-gons and zero-area faces with visual debug spikes.* |

---

## ✨ Key Features

### 🏗 Preparation & Cleanup
- **One-Click Prep:** Instantly applies all transforms (Location, Rotation, Scale) and moves the object to the world origin.
- **Smart Pivot:** Automatically calculates the bounding box and aligns the Origin to the **Bottom Center** — the industry standard for props and modular environment pieces.
- **Automated Naming:** Batch-adds user-defined prefixes (e.g., `SM_` for Static Meshes) to all selected objects.

### 🔍 Pipeline Validation (QA)
- **Topology Scanner:** Identifies N-gons (>4 vertices) and Zero-Area faces that cause shading artifacts in-engine.
- **Visual Debug Spikes:** Generates temporary visual indicators ("spikes") pointing directly to problematic areas of the mesh for quick fixing.
- **One-Button Cleanup:** Instantly removes all validation helpers once the mesh is fixed.

### 📦 Batch Export
- **Smart Batching:** Exports every selected object as a separate `.fbx` file while maintaining local pivots.
- **Collection Awareness:** (Upcoming) Automated folder structure generation based on Blender Collections.

---

## ⚙️ Technical Specs
- **Target Version:** Blender 4.2+ (Full support for the new Extensions system).
- **Architecture:** Modular Python codebase (PEP8 compliant) designed for high performance and stability.
- **Context Sensitive:** Supports multi-object editing and batch operations.

---

## 📦 Installation

1. Download the latest **ExClick_v1.x.x.zip** from the [Releases](https://github.com/Saveliy13/ExClick/releases) page.
2. Open Blender 4.2 or newer.
3. Navigate to **Edit -> Preferences -> Get Extensions**.
4. Click the **arrow icon** in the top-right corner and select **Install from Disk...**
5. Select the downloaded `.zip` file.

---

## 🛠 About the Developer
Developed by **Saveliy Izmailov**, a Technical Artist with 4+ years of experience specializing in procedural workflows and pipeline automation.

- **LinkedIn:** [Saveliy Izmailov](https://www.linkedin.com/in/saveliy-izmailov/)
- **ArtStation:** [Portfolio](https://www.artstation.com/saveliy)
- **Project Repo:** [GitHub/ExClick](https://github.com/Saveliy13/ExClick)

---
*"Turning manual technical debt into a one-click solution."*
