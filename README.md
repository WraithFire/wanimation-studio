# 📽️ Wanimation Studio

**Wanimation Studio** is a WAN editing tool for **Pokémon Mystery Dungeon: Explorers of Sky** that makes it easy to create, edit, and manage WAN sprites.

It includes three main tools:

- The **Sprite Generator**, which converts frame images into fully functional **WAN sprites** without requiring you to handle the underlying complexity of the WAN format.
- The **Frames Generator**, which reconstructs frames from existing WAN sprites so they can be edited in external tools such as **Aseprite**.
- The **WAN Converter**, which lets you extract WAN files into editable folders or rebuild them back into WAN files.

## 🎨 What Can You Create?

Wanimation Studio can create most WAN sprites used in the game, except for Pokémon character sprites:

- **Objects:** Animated sprites used in **GROUND mode**.
  <div align="center">
      <img src="docs/images/scizor.gif" alt="Object Animation Example (Scizor)" />
  </div>

- **Script Effects:** Animated effects used in **Scripts**.
  <div align="center">
      <img src="docs/images/cheer.gif" alt="Script Effect Example (Cheer)" />
  </div>

- **Move Animations:** Animated effects used for **Pokémon moves**.
  <div align="center">
      <img src="docs/images/blast.gif" alt="Move Animation Example (Blast)" />
  </div>

- **Dungeon Animations:** Animated sprites used in **DUNGEON mode**.
  <div align="center">
      <img src="docs/images/dungeon.gif" alt="Dungeon Animation Example" />
  </div>


## 💾 Installation

You can download pre-built **executables** from the [Releases Page](https://github.com/WraithFire/wanimation-studio/releases/latest).
These are ready-to-run builds for Windows and macOS.

If you prefer, you can also [run from source code](#linuxrun-from-source-code) — especially handy if your antivirus really hates unknown executables.

## Windows

1. Download **`wanimation_studio_windows.zip`**
2. Extract the ZIP file and open the extracted folder
3. Double-click **`wanimation_studio.exe`** to run.

> ⚠️ If Windows Defender warns you about an unrecognized app:
>
> -   Click **"More info"**
> -   Then click **"Run anyway"**

## macOS

**For Intel Macs:**

1. Download **`wanimation_studio_mac_intel.dmg`**
2. Open the DMG file and drag **Wanimation Studio** into **Applications**

**For Apple Silicon (M1/M2/M3):**

1. Download **`wanimation_studio_mac_arm64.dmg`**
2. Open the DMG file and drag **Wanimation Studio** into **Applications**

> ⚠️ If macOS blocks the app:
>
> -   Open **System Preferences → Security & Privacy**
> -   Click **“Open Anyway”** for _Wanimation Studio_

## Linux/Run from source code

**Requirements:**

-   Python 3.8 or higher
-   pip (Python package manager)
-   tkinter (Python Tk GUI toolkit)

**Installation Steps:**

1. **Get the source code:**
   You can either **clone the repository** or **download the ZIP file** from this repository.

    - **Option 1: Clone the repository (recommended)**

        ```bash
        git clone https://github.com/WraithFire/wanimation-studio
        ```

    - **Option 2: Download the ZIP file**

        - Direct link: [Download ZIP](https://github.com/WraithFire/wanimation-studio/archive/refs/heads/master.zip)
        - After downloading, extract the ZIP file to your desired location.
        - Once extracted, **open terminal** in the extracted folder, **skip Step 2**, and continue from **Step 3** below.

2. **Navigate into the project directory:**

    ```bash
    cd wanimation-studio
    ```

3. **Install dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

4. **Run the application:**

    ```bash
    python wanimation_studio.py
    ```

## 🤝 Contributing

Contributions are welcome!
If you have ideas, improvements, or bug fixes:

-   Open an **issue**
-   Or submit a **pull request**

## 🏆 Credits

Special thanks to the following community members:

-   **psy_commando** - for extensive documentation and the [GFX Crunch](https://github.com/PsyCommando/ppmdu_2) tool
-   **palika** - for the incredibly useful [Animated Object Guide](https://docs.google.com/document/d/1ckoH65jPlHYZAVn0PMxO3zsuhlzpR3pQ3fOjljqyqD0)
-   **JaiFain** - for extensive testing and valuable feedback

## 📜 License

This project is licensed under the **GNU General Public License v3.0**.
See the [LICENSE](LICENSE) file for full terms.

## 💬 Support

Need help?

1. Start by reading the [documentation](docs/README.md) — it explains how to use the tool and what each configuration means.
2. If the documentation doesn’t answer your question, feel free to message me on Discord: **@wraith_fire**
