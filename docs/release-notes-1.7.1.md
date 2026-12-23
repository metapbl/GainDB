## Gain dB 1.7.1

Analyze and even out MP3 loudness without re-encoding, from the command line or a GUI. Refactored into Python from the mp3gain source (LGPL-2.1-or-later).

Corrections to the help window text. Nothing else changes: analysis numbers, tag formats and CLI output are the same as in 1.7.0.

### Fixed
- Undo and tags: the help said that analysis values are stored in the file's tag. They are stored only when Track Gain or Album Gain is applied; values that were only analyzed are lost when you close the program.
- Reading the columns: an empty clipping column in an analyzed file means that there is no clipping, and the album columns are filled in only after Album Analysis. The help said that every empty cell means the file has not been analyzed.
- Maximizing features: the help now says that Max No-clip analysis stores the value it finds in the file's tag.

The corrections are in all six languages. The Chinese, Japanese, Spanish and Russian texts are AI translations that no native speaker has reviewed.

### Verification
- CI on Windows, macOS and Ubuntu (Python 3.13). On macOS and Ubuntu the results are compared with the original mp3gain 1.6.2 CLI.
- The help window was checked on macOS in all six languages, in the light and dark themes.

### Download
- `GainDB-1.7.1-windows.zip`: Windows build (onedir). Unzip and run `GainDB.exe`; keep the whole folder together. ffmpeg is not included, see [Installing ffmpeg](https://github.com/metapbl/GainDB/blob/main/README.md#installing-ffmpeg).
- macOS/Linux: run from source (`pip install -r requirements.txt`, then `python -m gui` or `python gaindb_cli.py`).

License texts (LGPL-2.1-or-later, NOTICE, third-party and Qt LGPLv3) are in the `licenses/` folder of the zip.
