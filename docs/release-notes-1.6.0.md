## Gain dB 1.6.0

Analyze and even out MP3 loudness without re-encoding, from the command line or a GUI. Refactored into Python from the mp3gain source (LGPL-2.1-or-later).

The GUI now takes its colors from your system and follows Windows high-contrast themes. Analysis numbers, tag formats and CLI output are unchanged.

### Changed
- New Arche Light/Dark theme: window, text, selection and accent colors come from the system, so the app matches your Windows light/dark setting and accent color. Text keeps at least 4.5:1 contrast.
- High contrast: when a Windows contrast theme (Aquatic, Desert, Dusk, Night sky) is on, the app uses its colors. Options > Theme is greyed out and says to change it in system settings; when high contrast is turned off, your saved choice comes back.
- Menus: unchecked options show an empty box, and the Theme and Language menus show a dot on the chosen item, like Windows 11 menus.
- Toolbar separators are easier to see.
- The "Drag MP3 files or folders here" hint is easier to read.

### Verification
- CI on Windows, macOS and Ubuntu (Python 3.13). On macOS and Ubuntu the results are compared with the original mp3gain 1.6.2 CLI.
- The Windows build was checked by hand in light, dark and Windows contrast themes (Desert and a dark contrast theme).

### Download
- `GainDB-1.6.0-windows.zip`: Windows build (onedir). Unzip and run `GainDB.exe`; keep the whole folder together. ffmpeg is not included, see [Installing ffmpeg](https://github.com/metapbl/GainDB/blob/main/README.md#installing-ffmpeg).
- macOS/Linux: run from source (`pip install -r requirements.txt`, then `python -m gui` or `python gaindb_cli.py`).

License texts (LGPL-2.1-or-later, NOTICE, third-party and Qt LGPLv3) are in the `licenses/` folder of the zip.
