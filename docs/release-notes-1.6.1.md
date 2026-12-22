## Gain dB 1.6.1

Analyze and even out MP3 loudness without re-encoding, from the command line or a GUI. Refactored into Python from the mp3gain source (LGPL-2.1-or-later).

A fix for files whose APE tag was removed by some tag editors. Analysis numbers, tag formats and CLI output are otherwise unchanged.

### Fixed
- Some tag editors remove an APE tag but leave its 32-byte header at the end of the file. Writing gain to such a file overwrote the last bytes of audio and left a broken tag header. Gain dB now removes only that leftover header and keeps the audio intact.
- A tag header with a broken ID is now rewritten as a valid header instead of being copied.

The original mp3gain behaves like the old version here; Gain dB differs on purpose to protect the audio. Files that were already written this way keep their damaged last bytes; writing gain again repairs the tag header only.

### Verification
- CI on Windows, macOS and Ubuntu (Python 3.13). On macOS and Ubuntu the results are compared with the original mp3gain 1.6.2 CLI.
- New tests for a file with only a leftover header and a file with a broken header ID.

### Download
- `GainDB-1.6.1-windows.zip`: Windows build (onedir). Unzip and run `GainDB.exe`; keep the whole folder together. ffmpeg is not included, see [Installing ffmpeg](https://github.com/metapbl/GainDB/blob/main/README.md#installing-ffmpeg).
- macOS/Linux: run from source (`pip install -r requirements.txt`, then `python -m gui` or `python gaindb_cli.py`).

License texts (LGPL-2.1-or-later, NOTICE, third-party and Qt LGPLv3) are in the `licenses/` folder of the zip.
