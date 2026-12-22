## Gain dB 1.7.0

Analyze and even out MP3 loudness without re-encoding, from the command line or a GUI. Refactored into Python from the mp3gain source (LGPL-2.1-or-later).

The GUI now has a built-in help window. Analysis numbers, tag formats and CLI output are unchanged.

### Added
- Help window: press F1 or choose Help > Gain dB Help. Pick a topic on the left: quick start, target volume, reading the columns, Track and Album Analysis and Gain, Constant Gain, the "Maximizing" features, clipping marks, undo and tags, what to do when something goes wrong, installing ffmpeg and keyboard shortcuts. It works offline, stays open next to the main window and follows the app's language and theme.
- Menu tooltips: point at a menu item to see its description. They may not appear in the macOS menu bar.

The help is available in English, Korean, Simplified Chinese, Japanese, Spanish and Russian. The Chinese, Japanese, Spanish and Russian texts are AI translations that no native speaker has reviewed.

### Verification
- CI on Windows, macOS and Ubuntu (Python 3.13). On macOS and Ubuntu the results are compared with the original mp3gain 1.6.2 CLI.
- New tests check that the help uses the same menu names as the app in all six languages.

### Download
- `GainDB-1.7.0-windows.zip`: Windows build (onedir). Unzip and run `GainDB.exe`; keep the whole folder together. ffmpeg is not included, see [Installing ffmpeg](https://github.com/metapbl/GainDB/blob/main/README.md#installing-ffmpeg).
- macOS/Linux: run from source (`pip install -r requirements.txt`, then `python -m gui` or `python gaindb_cli.py`).

License texts (LGPL-2.1-or-later, NOTICE, third-party and Qt LGPLv3) are in the `licenses/` folder of the zip.
