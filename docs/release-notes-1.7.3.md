## Gain dB 1.7.3

Analyze and even out MP3 loudness without re-encoding, from the command line or a GUI. Refactored into Python from the mp3gain source (LGPL-2.1-or-later).

This version fixes a bug that 1.7.2 introduced: in some MP3 files the gain was not applied although the program reported success. If you changed files with 1.7.2, please read "Files changed with 1.7.2" below. For intact files, analysis numbers, tag formats and CLI output are the same as in 1.7.2.

### Fixed
- If a file has other data before the audio, for example a second ID3v2 tag with a cover image, 1.7.2 could take a few bytes of that data for the start of the audio. It then skipped the real audio, but still wrote the gain to the tag. The start of the audio is now accepted only when a second matching frame follows it. The original mp3gain does not make this check.
- macOS build command: the installed app is now deleted only after the new one is in place. The command also stops if GainDB was opened during the build, and the message is correct when the app was installed but could not be opened.
- macOS: disabled text is now gray instead of black.
- The temporary folder for theme icons is now removed when the program closes, and changing the theme no longer fails if that folder was deleted while the program was open.

### Files changed with 1.7.2
Most files are not affected. To check, turn on Options > Re-calculate (do not read tags), add your files to an empty list and run Track Analysis. If the volume of a file is not at the target you applied, it may be affected:
1. Do not use Undo on it. Undo would change the volume by an amount that was never applied.
2. Right-click the file and choose Remove Tags from Files.
3. Analyze it and apply the gain again.

Do this only for affected files: removing the tags also removes the information that Undo needs. In affected files a few bytes of the data before the audio, such as the cover image, may also have been changed, and these steps do not restore them.

### Corrections to the 1.7.2 notes
- Changing gain needs permission to create files in the folder of the MP3. Without it, the change is refused with an error and the file stays unchanged.
- The memory use of the CLI still grows by about the size of the MP3 file, not by the length of the decoded audio.

### Verification
- CI on Windows, macOS and Ubuntu (Python 3.13). On macOS and Ubuntu the results are compared with the original mp3gain 1.6.2 CLI.
- The macOS build command was tested on GitHub runners with macOS 15 and 26, on Apple Silicon and Intel: first install, update with settings kept, and stopping while the app is running. On the macOS 26 (Intel) runner the window took 6 to 8 minutes to appear, and earlier runs there failed because it did not appear within 10 minutes; the macOS icon service on that runner answered slowly. This version has not been tried on a real Mac.

### Download
- `GainDB-1.7.3-windows.zip`: Windows build (onedir). Unzip and run `GainDB.exe`; keep the whole folder together. ffmpeg is not included, see [Installing ffmpeg](https://github.com/metapbl/GainDB/blob/main/README.md#installing-ffmpeg).
- macOS: there is no ready-made app; use the [build command](https://github.com/metapbl/GainDB/blob/main/README.md#installation), or run from source.
- Linux: run from source (`pip install -r requirements.txt`, then `python -m gui` or `python gaindb_cli.py`).

License texts (LGPL-2.1-or-later, NOTICE, third-party and Qt LGPLv3) are in the `licenses/` folder of the zip.
