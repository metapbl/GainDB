## Gain dB 1.7.2

> **Please use [1.7.3](https://github.com/metapbl/GainDB/releases/tag/v1.7.3) instead.** In some MP3 files, 1.7.2 does not apply the gain although it reports success. Do not use Undo on such files; the 1.7.3 notes explain how to find and repair them.

Analyze and even out MP3 loudness without re-encoding, from the command line or a GUI. Refactored into Python from the mp3gain source (LGPL-2.1-or-later).

macOS users can now build GainDB as an app with one command. This version also fixes a bug that applied Album Gain twice, and several problems with damaged or unreadable files. For intact files, analysis numbers, tag formats and CLI output are the same as in 1.7.1.

### New
- macOS: one command installs what is missing (Apple's Command Line Tools, Python, ffmpeg), builds `GainDB.app` on your own Mac, puts it in the Applications folder and opens it. Run it again to update; your settings are kept. It needs macOS 15 or later, on Apple Silicon or Intel. On Apple Silicon, install [Homebrew](https://brew.sh) first. See [Installation](https://github.com/metapbl/GainDB/blob/main/README.md#installation).

### Fixed
- Album Gain applied the change again when it was pressed twice after Album Analysis, or pressed after Track Gain. The list still showed the target volume, so the wrong volume was easy to miss. If this happened to your files, select them and use Undo: it takes back all gain changes (parts where the gain had reached its limit of 0 or 255 may differ slightly).
- Analyzing a badly damaged MP3 could hang forever and ignore Cancel.
- Changing gain now writes a temporary file and then replaces the original, so a power failure or an unplugged drive no longer destroys the MP3. A file that another program holds open may now be refused with an error; it stays unchanged. On macOS and Linux the replaced file gets a new creation date, and macOS Finder tags are lost.
- Data that only looks like MP3 audio, for example in a damaged part of a file, is no longer read or changed as audio. This matches mp3gain.
- Applying Track Gain twice with different targets stored wrong minimum and maximum gain values in the tag (`MP3GAIN_MINMAX`). The audio was not affected.
- The target volume can no longer be changed while a task is running, which left values for the old target in the list.
- CLI: a missing, read-only or unsuitable file no longer stops the whole run. The error is printed, the other files are processed, and the exit code is 1.
- CLI: memory use no longer grows with the length of the file (about 50 MB instead of 1 GB for a 10-minute file).
- CLI: files whose names start with `-` can be analyzed, and `-s i` no longer overwrites an existing `.TMP` file. `-T` is still accepted but now writes the same way as `-t`.
- macOS: the system shortcut Shift+Cmd+/ now opens the Help menu. F1 opens the help window, as before.

### Verification
- CI on Windows, macOS and Ubuntu (Python 3.13). On macOS and Ubuntu the results are compared with the original mp3gain 1.6.2 CLI.
- The macOS build script was tested on GitHub runners with macOS 15 (Apple Silicon and Intel) and macOS 26 (Apple Silicon): first install, update with settings kept, and stopping while the app is running. On the macOS 26 (Intel) runner the final code was built and installed, but its window did not appear within 10 minutes; the macOS icon service there did not answer other programs either. An earlier build passed there after 8 to 10 minutes.
- Before the fixes above were added, the script was also checked by hand in a macOS 26 (Intel) virtual machine: the app opened, analyzed an MP3 file with the same result as on Windows, and kept its language after a rebuild. It has not been tried on a real Mac.

### Download
- `GainDB-1.7.2-windows.zip`: Windows build (onedir). Unzip and run `GainDB.exe`; keep the whole folder together. ffmpeg is not included, see [Installing ffmpeg](https://github.com/metapbl/GainDB/blob/main/README.md#installing-ffmpeg).
- macOS: there is no ready-made app; use the build command above, or run from source.
- Linux: run from source (`pip install -r requirements.txt`, then `python -m gui` or `python gaindb_cli.py`).

License texts (LGPL-2.1-or-later, NOTICE, third-party and Qt LGPLv3) are in the `licenses/` folder of the zip.
