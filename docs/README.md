# Table of Contents

- [WAN Files](#wan-files)
- [Sprite Format](#sprite-format)
    - [Palette](#palette)
    - [Sprite Modes](#sprite-modes)
    - [Frame Creation](#frame-creation)
    - [Export Format](#export-format)
- [Sprite Generator](#sprite-generator)
    - [Sprite Generator Configurations](#sprite-generator-configurations)
    - [Sprite Generator Usage](#sprite-generator-usage)
    - [Importing In-Game](#importing-in-game)
- [Frames Generator](#frames-generator)
    - [Frames Generator Configurations](#frames-generator-configurations)
    - [Frames Generator Usage](#frames-generator-usage)
    - [Importing Cel Images](#importing-cel-images)
- [WAN Converter](#wan-converter)

# WAN Files

**WAN** is a binary sprite format used by **Pokémon Mystery Dungeon: Explorers of Sky** to store animated sprites. Most animated assets in the game—ranging from objects to Pokémon sprites—are stored as WAN files.

WAN files exist in three types:

- **Type 0**  
  Used for **objects** and **common animations**.  
  Type 0 WAN files use **4bpp mode** and are primarily located in the `data/GROUND` folder.

- **Type 1**  
  Used for **Pokémon sprites**.  
  Type 1 WAN files use **4bpp mode** and are stored in the pack files  
  `monster.bin`, `m_ground.bin`, and `m_attack.bin`.

- **Type 2**  
  Used for **effects**, including move animations and script effects.  
  Type 2 WAN files use **8bpp mode**, with the only exception being the **4bpp base sprite**.  
  Most of these files are stored in the `effect.bin` pack file.

# Sprite Format

WAN sprites can be created in two modes: **4bpp** and **8bpp**. While both modes behave similarly at a high level, they differ in how palettes are handled and how sprite data is structured internally. Since the **WAN Writer** manages the internal structure, this section focuses only on **palette behavior**.

## Palette

The game uses **palette slots** to store colors. There are **16 slots**, each containing **16 colors**, for a total of **256 colors**. The first color in every slot is always transparent, leaving **240 usable colors** overall.

<div align="center">
    <img src="images/palette.png" alt="Palette Example" />
</div>

These palette slots are shared across all animations currently visible on screen, with the exact allocation determined by the sprite mode.

## Sprite Modes

The game supports two sprite modes but can only render one mode at a time. Mixing **4bpp** and **8bpp** sprites on screen causes palette conflicts, resulting in incorrect colors.


### 4bpp Mode
---

The **4bpp mode** is used in **GROUND mode**. Most WAN files that run in GROUND mode—such as objects—use this format.

**4bpp Base**

The **4bpp base** is the second WAN file (**entry 1**) in `effect.bin`. This file is always loaded first whenever a 4bpp WAN appears on screen.

Its palette occupies the **first 4 palette slots**. The remaining **12 slots** are available to 4bpp standalone animations and change depending on which WAN files are currently loaded.

<div align="center">
    <img src="images/4bpp_base.gif" alt="4bpp Base Example" />
</div>

This WAN file contains commonly used GROUND-mode animations, such as emotion VFX and other common effects.

**4bpp Standalone**

The game reserves **12 palette slots** for 4bpp standalone animation palettes. These slots are shared across all visible 4bpp standalone animations, meaning the **combined** palette usage of all standalone animations on screen cannot exceed **12 slots**.

Standalone animations can also use colors from the **4 palette slots** reserved for the 4bpp base. In theory, this allows a single 4bpp standalone animation to use up to **240 visible colors**.

<div align="center">
    <img src="images/4bpp_standalone.gif" alt="4bpp Standalone Example" />
</div>

These WAN files are typically used for objects and other common animations.

### 8bpp Mode
---

The **8bpp mode** is used in **DUNGEON mode**. Most WAN files that run in DUNGEON mode—such as move animations—use this format.

**8bpp Base**

The **8bpp base** is split across two WAN files:

- **Animation Base** — the first WAN file (**entry 0**) in `effect.bin`
- **Image Base** — the last WAN file (**entry 292**) in `effect.bin`

Together, these two files form the complete 8bpp base. This base is always loaded first whenever an 8bpp WAN appears on screen.

Its palette occupies the **first 13 palette slots**. The remaining **3 slots** are available to 8bpp standalone animations and change depending on which WAN files are loaded.

<div align="center">
    <img src="images/8bpp_base.gif" alt="8bpp Base Example" />
</div>

This base contains commonly used DUNGEON-mode animations, such as stat increase/decrease VFX and other common effects.

**8bpp Standalone**

The game reserves **3 palette slots** for 8bpp standalone animation palettes. These slots are shared across all visible 8bpp standalone animations, meaning the **combined** palette usage of all standalone animations on screen cannot exceed **3 slots**.

Standalone animations can also use colors from the **13 palette slots** reserved for the 8bpp base. In theory, this allows a single 8bpp standalone animation to use up to **240 visible colors**.

<div align="center">
    <img src="images/8bpp_standalone.gif" alt="8bpp Standalone Example" />
</div>

These WAN files are typically used for move animations and other script effects.

## Frame Creation

When creating frame images for a WAN sprite, the first step is choosing the **sprite category**:
**4bpp base**, **8bpp base**, **4bpp standalone**, or **8bpp standalone**.

**Base sprites** define the base palette for their mode and can use palette slots up to the base limit.

For **standalone** WAN sprites:

- If you **use the base sprite palette**, your available palette includes:
  - The base sprite palette, plus
  - Any additional palette slots up to the standalone category limit

- If you **do not use the base sprite palette**, your palette consists only of:
  - Palette slots up to the standalone category limit

Once these decisions are made, you can begin creating your **cel images**.

### What Is a Cel?

A **cel** (short for *celluloid*) is a single image used within a specific **frame** and **layer** of an animation. A cel may be empty or contain image data, and multiple cels are stacked together to form a complete frame.

<div align="center">
    <img src="images/cel.png" alt="Cel example" />
</div>

As shown above, each frame of this sprite is composed of **three cels**, layered together to produce the final rendered frame.

Ideally, each cel should use only **one palette slot**, but using multiple slots per cel is supported—the **Sprite Generator** will handle palette assignment internally.

## Export Format

After creating your cel images, you’ll need to export them from your image-editing tool.

The **Sprite Generator** supports two input formats:

- **Individual Cels**
- **Spritesheets**

In **both formats**, layers are stacked in ascending order: higher layers are drawn on top of lower ones  
(Layer 1 covers Layer 0, Layer 2 covers Layer 1, and so on).

### Individual Cels

Frames are exported as separate cel images using the following naming pattern:

`Frame-[frame]-Layer-[layer].png`

Example:

<div align="center">
    <img src="images/individual_cels.png" alt="Individual Cels Example" />
</div>

If you’re using **Aseprite**, you can use the [Export Cels Script](https://github.com/WraithFire/aseprite-scripts/blob/master/export-cels.lua), which automatically exports all cel images in the correct format.

If you’re using another image editor, you’ll need to export the cels manually by toggling layer visibility on and off and exporting each cel individually.

### Spritesheets

In spritesheet mode, all cels from the same layer are packed into a grid.  
Frames are read **left to right, top to bottom**, and every layer must use the same grid size (same number of rows and columns).

Spritesheets must follow this naming pattern:

`SheetLayer-[layer]-Row-[rows]-Column-[columns].png`

Example:

<div align="center">
    <img src="images/sprite_sheets.png" alt="Spritesheets Example" />
</div>

Aseprite supports spritesheet export natively. Use **File -> Export Spritesheet** to generate the spritesheets.

If you’re using another image editor, you’ll need to export spritesheets using that tool’s own workflow.

> **Note:** Use **either** individual cel images **or** spritesheets in a folder — mixing the two is not supported.

### Image Requirements

All cel images must meet the following requirements to be compatible with the **Sprite Generator**:

1. **Image Format**
   - Images must be **indexed PNGs** (palette-based), not RGB or RGBA
   - All cel images must share the **same global palette**

2. **Image Dimensions**
   - All cel images must have the **same dimensions**
   - Mismatched image sizes will result in validation errors

# Sprite Generator

The **Sprite Generator** lets you turn your cel images into fully functional WAN sprites. It handles all the underlying complexity of the WAN format, allowing you to focus on creating animations instead of worrying about technical details.

## Sprite Generator Configurations

These are the configuration options used by the Sprite Generator. They determine which type of WAN sprite is generated and define the properties of the WAN sprite.

### Frames Folder
---
The folder containing your cel images, in either **individual cels** or **spritesheets** format.

Images must follow the naming conventions described in [Export Format](#export-format).

### Displace Sprite
---
<div align="center">
    <img src="images/displacement.png" alt="Displacement Example" />
</div>

Every sprite exists within its own local coordinate space, centered at **(256, 512)**.

Anything **above** this center point appears **in front of the actor**, while anything **below** it appears **behind the actor**.

By default, the sprite is positioned so that its own center aligns with this coordinate-space center.

You can offset the sprite’s position by adjusting the **X** and **Y** values under **Displace Sprite**.

- **X** increases to the right and decreases to the left
- **Y** increases downward and decreases upward

For example, if you set **Displace Sprite** to:

- **X = +sprite_width / 2**
- **Y = +sprite_height / 2**

…the sprite’s **top-left corner** will align with the coordinate-space center, making it appear entirely **below** the actor.

**Quick Select Buttons:**

- **TopL:** Aligns the coordinate-space center with the sprite’s **top-left corner**
- **TopR:** Aligns the coordinate-space center with the sprite’s **top-right corner**
- **Center:** Aligns the coordinate-space center with the sprite’s **center**
- **BottomL:** Aligns the coordinate-space center with the sprite’s **bottom-left corner**
- **BottomR:** Aligns the coordinate-space center with the sprite’s **bottom-right corner**

### Sprite Category
---
Specifies the type of WAN sprite to generate. Currently supported types:

- `4bpp_base`
- `4bpp_standalone`
- `8bpp_base`
- `8bpp_standalone`

### Flags
---
**Tiles Mode**

When enabled, all chunks are preloaded into the tile map at once.

This mode uses more memory than standard mode, where only the chunks needed for the current frame are loaded.

**Base Palette**

Enabling this option tells the Sprite Generator that the animation uses colors from the base animation palette. This allows the sprite to use more colors than its standalone palette would normally permit.

### Min Density
---
Each image is divided into **chunks**, which are smaller portions of the image.

Chunks are made up of **tiles**, and the game requires chunk dimensions to be powers of two (8, 16, 32, or 64). The smallest possible chunk is **8×8 pixels**, which corresponds to a single tile.

**Min Density** sets the minimum percentage of non-transparent tiles required in each row and column for a chunk to be valid.

<div align="center">
    <img src="images/min_density.png" alt="Min Density Example" />
</div>

For example, the image above shows a **32×32 px** chunk visualized as a **4×4** grid of **8×8 px** tiles.

If **Min Density** is set to **50%**, at least **2 tiles** in every row and column must contain non-transparent pixels.

In this example, **row 3** has only **1 non-transparent tile**, so the chunk is invalid.

### Scan Options
---
**Intra-Frame Scan**

Searches for repeated chunks within the same frame.

If duplicate chunks are found, the Sprite Generator reuses the chunk data instead of storing duplicates, reducing memory usage. This allows more sprites to be displayed on screen without hitting memory limits.

**Inter-Frame Scan**

Searches for repeated chunks across different frames.

For example, if **Frame 1** and **Frame 2** share roughly 80% of their content, only the remaining 20% will generate new chunks. The shared chunks are reused, reducing the total number of chunks.

**Chunk Sizes**

Defines which chunk dimensions the Sprite Generator checks during both **Intra Frame** and **Inter Frame** scans.

Enabled sizes are checked from largest to smallest, prioritizing larger chunks since they are more memory efficient.

**Valid sizes:**

```
64x64  64x32  32x64
32x32  32x16  16x32
32x8   8x32   16x16
16x8   8x16   8x8
```

Avoid enabling **16×8**, **8×16**, and **8×8** whenever possible. These smaller sizes tend to waste memory, as each memory block can store up to **4 tiles**, leaving blocks partially unused.

### Animation Settings
---
An **animation** consists of a sequence of frames, each displayed for a specific duration measured in **ticks**  
(**60 ticks = 1 second**).

To create a **static sprite**, define a single animation with only one frame. The duration value is irrelevant—the frame will remain visible indefinitely.

**Example structure:**

```

Animation 1:
├── Frame 2: 15 ticks
├── Frame 3: 15 ticks
├── Frame 4: 15 ticks
└── Frame 5: 15 ticks

Animation 2:
├── Frame 1: 15 ticks
└── Frame 2: 15 ticks

```

## Sprite Generator Usage

<div align="center">
    <img src="images/sprite_generator.png" alt="Sprite Generator" />
</div>

<br />

**How to Use:**

1. **Select your folder**  
   Choose the folder containing your cel images.  
   The tool will automatically validate them and report any errors before generation.

2. **Adjust your configuration**  
   Configure sprite settings and define your animation sequences.

3. **Click “Generate Sprite”**  
   The tool will build the sprite and organize all generated files correctly.

   After generation, the console displays a summary with useful statistics, such as:

```

Sprite Info:
[INFO] Maximum Memory Used by Animation: 18
[INFO] Total Colors Used: 32
[INFO] Total Unique Chunks: 38

Frames Info:
[INFO] Frame-1: Total Chunks = 11 and Memory Usage = 16
[INFO] Frame-2: Total Chunks = 10 and Memory Usage = 18
[INFO] Frame-3: Total Chunks = 10 and Memory Usage = 15
[INFO] Frame-4: Total Chunks = 9 and Memory Usage = 13

```

If your sprite exceeds the game’s limits, the tool will display warnings so you can adjust your settings or simplify the sprite.

Once generation is complete, the resulting WAN sprite will be placed inside the selected directory.

> **Note:** If you modify the cel images and want to regenerate the sprite, you must reselect the folder or reload the configuration so the images are validated again.

## Importing In-Game

After creating your WAN sprite, you must import it into the game. WAN files are stored either as **standalone files** or inside **pack files**.

### Standalone WAN Files

Standalone WAN files exist directly in the ROM’s file system. For example, **objects** are stored as individual WAN files inside the `data/GROUND` folder.

To modify standalone WAN files, unpack the ROM, apply your changes, and repack it.

#### Objects

**SkyTemple** supports importing and exporting object WAN files through its UI.

- On **macOS** and **Linux**, WAN files can be imported and exported directly.
- On **Windows**, SkyTemple uses `GfxCrunch` by default, which exports WAN files in an **extracted format** that is **not compatible** with Wanimation Studio.

If you are using Wanimation Studio on Windows, you must disable `GfxCrunch`.

**Disabling GfxCrunch on Windows:**

1. Open SkyTemple’s data folder:
  - Right-click **SkyTemple** -> **Open file location** -> `_internal\data`
  - Or navigate to `C:\Program Files\SkyTemple\_internal\data`
2. Rename `ppmd_gfxcrunch.exe` to something else  
(for example, `ppmd_gfxcrunch_backup.exe`)

After this, SkyTemple will import and export WAN files directly.

> **Note:** If SkyTemple shows a preview error for the imported object, this is normal. Its previewer uses an older understanding of the format and may not fully support sprites created with Wanimation Studio. The object will still function correctly in-game.

### Pack Files

Pack files (`.bin`) are containers used by the game to bundle multiple assets together, such as sprites and effects.

Most WAN files are stored inside pack files, for example:

- **Type 1** (Pokémon sprites):  
`monster.bin`, `m_ground.bin`, `m_attack.bin`
- **Type 2** (Effects):  
`effect.bin`

You can use [Pack Explorer](https://github.com/wraithfire/pack-explorer) to export and import WAN files from these pack files.

# Frames Generator

The **Frames Generator** converts an existing WAN file back into its cel images. This allows us to inspect and modify existing WAN sprites with ease.


## Frames Generator Configurations

These are the configuration options used by the Frames Generator. They determine how a WAN sprite is reconstructed into cel images.

### Input Sprite
---
Accepts either a WAN file or an extracted WAN folder containing all the required data to reconstruct the cel images.

```

your_folder/
├── imgs/
│   ├── 0.png
│   ├── 1.png
│   ├── 2.png
│   └── ...
├── palette.pal
├── frames.xml
└── animations.xml

```

**How to Obtain These Files:**

These files are typically:

- Generated by the **Sprite Generator**
- Extracted from the game using external tools

### Base Sprite
---
Some WAN files rely on **base sprite** palette colors and require the corresponding base sprite for accurate color reconstruction.

This option is **optional** and should only be provided when the tool explicitly requests it.

### Avoid Overlap
---
When reconstructing frames, chunks may overlap. The **Avoid Overlap** setting controls how the Frames Generator defines and handles these overlaps.

If overlaps are detected, chunks are placed on separate layers to prevent visual conflicts.

**Chunk + Palette**  
The strictest mode. Two chunks are considered overlapping if:

- Their areas intersect, and
- They use different palette groups

**Pixel + Palette**  
The balanced mode. Two chunks are considered overlapping if:

- Two non-transparent pixels occupy the same position, and
- They use different palette groups

**Palette**  
The lenient mode. Two chunks are considered overlapping if:

- They use different palette groups

**None**  
Disables overlap detection. All chunks are placed on a single layer per frame.

### Export Format
---
Defines the output format for the reconstructed frames:

- **Individual Cels** — exports each cel as a separate image
- **Spritesheets** — combines cels into spritesheets by layer

## Frames Generator Usage

<div align="center">
    <img src="images/frames_generator.png" alt="Frames Generator" />
</div>

<br />

**How to Use:**

1. **Select your folder**  
   Choose a WAN file or an extracted WAN folder.  
   The tool validates the sprite and notifies you if a base sprite is required or if any issues are detected.

2. **Adjust your configuration**  
   Set your preferred **Avoid Overlap** mode and **Export Format**.

3. **Click “Generate Frames”**  
   The tool reconstructs each cel image by assembling chunks in order and applying the correct palettes.

   After generation:
   - The console displays the total number of frames generated.
   - A **`config.json`** file is created, which can be loaded into the **Sprite Generator** later to rebuild the sprite using the same settings.

Once the process completes, the reconstructed **cel images** are placed in a newly created folder alongside the WAN file (if a file was selected) or inside the selected folder (if an extracted WAN folder was used).

## Importing Cel Images

After generating cel images, you can import them into an image editor to inspect or edit them before rebuilding the sprite into a WAN file.

### Aseprite

If you’re using **Aseprite**, you can use the [Import Cels Script](https://github.com/WraithFire/aseprite-scripts/blob/master/import-cels.lua), which automatically imports all cel images in the correct format.

Aseprite also supports importing **spritesheets** natively. Use **File → Import Sprite Sheet** to import the spritesheets.

### Other Image Editors

If you’re using a different image editor, follow that tool’s standard workflow for importing multiple images or spritesheets.

# WAN Converter

<div align="center">
    <img src="images/wan_converter.png" alt="WAN Converter" />
</div>

<br />

The **WAN Converter** provides direct conversion between WAN files and extracted folder format.

### Generate WAN

Converts an extracted WAN folder back into a single WAN file.

**Usage:**

1. Select the extracted WAN folder
2. Click **Generate WAN**
3. The generated WAN file will be placed in the same directory

### Extract WAN

Extracts a WAN file into an editable folder structure.

**Usage:**

1. Select a WAN file
2. Click **Extract WAN**
3. A new folder containing all sprite data will be created
