<p align="center">
  <strong>Language:</strong>
  <a href="README.md">English</a> |
  <a href="README.ko.md">한국어</a> |
  <a href="README.zh-CN.md">简体中文</a> |
  <a href="README.ja.md">日本語</a> |
  <a href="README.es.md">Español</a> |
  <a href="README.ru.md">Русский</a>
</p>

# Gain dB

<p align="center">
  <a href="https://github.com/metapbl/GainDB/releases"><img alt="Release" src="https://img.shields.io/github/v/release/metapbl/GainDB?style=flat-square"></a>
  <a href="LICENSE"><img alt="License: LGPL-2.1-or-later" src="https://img.shields.io/badge/license-LGPL--2.1--or--later-blue?style=flat-square"></a>
  <a href="#requirements"><img alt="Python 3.13+" src="https://img.shields.io/badge/python-3.13%2B-3776AB?style=flat-square&logo=python&logoColor=white"></a>
  <a href="#installation"><img alt="OS: Windows, macOS, Linux" src="https://img.shields.io/badge/os-Windows_%7C_macOS_%7C_Linux-lightgrey?style=flat-square"></a>
</p>

Analyze and even out MP3 loudness without re-encoding, from the command line or a GUI.

## What it does

Gain dB measures how loud your MP3 files sound and evens them out
**without re-encoding**, so there is no quality loss. It was refactored into
Python from a reading of the mp3gain source and gives the same results as
mp3gain: the same dB values, gain steps and tags.

- **Lossless gain change.** Each MP3 frame has an 8-bit `global_gain` field.
  Changing it by N steps scales the sound by `2^(N/4)` (about 1.5 dB per
  step) without touching the audio data, and the change can be undone.
- **Loudness analysis.** The audio is decoded with ffmpeg and measured with
  the ReplayGain algorithm to find the change needed to reach a target
  loudness (89 dB by default).
- **Track and Album modes.** Track gain evens out each file. Album gain
  applies one shared change so the loudness differences between tracks stay
  as they are.
- **Tags.** Reads, writes and removes ReplayGain and mp3gain tags in APEv2
  (default) or ID3v2, including the undo information.
- **CLI and GUI.** A command-line tool with the mp3gain options, and a
  PySide6 GUI for Windows and macOS with dark and light themes, six
  languages (English, 한국어, 简体中文, 日本語, Español, Русский) and the
  options of the original mp3gain GUI.

Gain dB works on **MP3 files only**, by design: the lossless technique
depends on the MP3 `global_gain` field, which other formats do not have.

## Screenshots

<table>
  <tr>
    <th>Light</th>
    <th>Dark</th>
  </tr>
  <tr>
    <td><img src="docs/images/main-light-v6.png" alt="Gain dB main window in the light theme after Album Analysis of four sample MP3 files"></td>
    <td><img src="docs/images/main-dark-v6.png" alt="Gain dB main window in the dark theme after Album Analysis of four sample MP3 files"></td>
  </tr>
</table>

Album Analysis of four sample files, showing each file's volume and its Track and Album gain.

## Requirements

- **ffmpeg and ffprobe** — needed for analysis. They are not bundled; install
  them yourself (see below). The macOS build command installs them for you.
- **To run from source:** Python 3.13 or newer. The packages (numpy,
  PySide6) are installed from `requirements.txt`.

### Installing ffmpeg

Gain dB needs both `ffmpeg` and `ffprobe`.

**Windows:**

```
winget install Gyan.FFmpeg
```

This installs both programs; open a new terminal afterwards. Or download the
"release essentials" build from https://www.gyan.dev/ffmpeg/builds/ and add its
`bin` folder to your PATH.

**macOS (Apple Silicon)**, with [Homebrew](https://brew.sh):

```
brew install ffmpeg
```

This installs both programs.

**macOS (Intel):** Homebrew has no ready-made ffmpeg for Intel and compiles it,
which takes a long time. Download `ffmpeg` and `ffprobe` from
https://evermeet.cx/ffmpeg/ instead and put both in `/usr/local/bin`.

**Linux (Debian, Ubuntu):**

```
sudo apt install ffmpeg
```

This installs both programs. On other distributions use your package manager, or
a static build from https://johnvansickle.com/ffmpeg/

Gain dB looks on your PATH first. If they are not there, it also checks
these folders in order, using a folder only if it holds both programs:

- **Windows:** `%LOCALAPPDATA%\Microsoft\WinGet\Links` (winget),
  `C:\ffmpeg\bin`, `%ProgramFiles%\ffmpeg\bin`
- **macOS:** `/opt/homebrew/bin`, `/usr/local/bin` (Homebrew; this covers
  apps started from Finder, which do not see your shell PATH)

## Installation

**Windows app:** download `GainDB-<version>-windows.zip` from
[Releases](https://github.com/metapbl/GainDB/releases), unzip it and run
`GainDB.exe` in the `GainDB` folder. No Python is needed.

**macOS app:** there is no ready-made app to download. One command builds
`GainDB.app` on your own Mac. Before you run it:

- It needs macOS 15 or later, on Apple Silicon or Intel.
- On Apple Silicon, install [Homebrew](https://brew.sh) first; it provides ffmpeg.
- If a window asks to install Apple's Command Line Tools, click Install.
- Terminal may ask for your Mac password. Nothing shows while you type it.
- It takes several minutes, longer on a slow Mac, and may print nothing for a while.

Paste this into Terminal:

```
curl -fsSL https://raw.githubusercontent.com/metapbl/GainDB/main/tools/build_macos.sh | bash
```

This installs what is missing (Apple's Command Line Tools, Python, ffmpeg),
builds the latest release, puts `GainDB.app` in the Applications folder and opens
it. To update, quit GainDB and run the same command again; your settings are kept.
The app is not signed with an Apple developer certificate and is meant only for
the Mac that built it. You can read
[the script](tools/build_macos.sh) before you run it.

**From source, Windows (Command Prompt):**

```
git clone https://github.com/metapbl/GainDB.git
cd GainDB
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**From source, macOS and Linux:**

```
git clone https://github.com/metapbl/GainDB.git
cd GainDB
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

This creates a virtual environment in `.venv`, activates it and installs the
packages into it. The commands below expect it to be active.

## Quick start

Run `GainDB.exe` (Windows) or open GainDB (macOS), or from source:

```
python -m gui
```

The main window opens. Add files or a folder, then choose
**Analysis > Album Analysis**, then **Modify > Album Gain**. The analysis fills
in the dB columns; the gain step changes the files and stores undo tags.

On the command line, analysis alone does not change the file:

```
python gaindb_cli.py song.mp3
```

```
song.mp3
Recommended "Track" dB change: -7.880000
Recommended "Track" mp3 gain change: -5
Max PCM sample at current gain: 30976.785156
Max mp3 global gain field: 210
Min mp3 global gain field: 158
```

The numbers depend on your file. A gain change of `-5` means the file would
be lowered by 5 steps (about 7.5 dB).

## Usage

### Command line

```
python gaindb_cli.py [options] <infile> [<infile 2> ...]
```

Common options (the same as mp3gain):

- `-r` apply Track gain so every file ends up at equal loudness
- `-a` apply one shared Album gain to every file
- `-k` lower the Track/Album gain as needed to avoid clipping
- `-s c` only show the stored tag info
- `-s d` only delete the stored tag info
- `-s i` store gain info in an ID3v2 tag (APEv2 is the default)
- `-u` undo previous changes, using the stored tag info
- `-o` print a tab-delimited, database-friendly listing

`python gaindb_cli.py -h` prints every option, and
`python gaindb_cli.py -? wrap` explains the `-w` wrap option.

```
# Apply Track gain to one file
python gaindb_cli.py -r song.mp3

# Apply Album gain to a folder's files, avoiding clipping
python gaindb_cli.py -a -k album/*.mp3

# Undo previous changes
python gaindb_cli.py -u song.mp3
```

Each command prints what it changed, file by file. Make a copy of your files
before the first run if you are unsure.

### Graphical interface

```
python -m gui
```

This opens the main window. It has file and folder lists, Track/Album
analysis and gain, a right-click menu, cancel, a log window and a tray icon.
The Language menu and Options > Theme change the screen at once. The
Options menu can keep file dates, avoid clipping in Track Gain, and always
recalculate instead of reading stored tags. Modify > Apply Constant Gain
changes files by a fixed number of steps, and Options > Enable "Maximizing"
features adds the max no-clip analysis and gain of the original mp3gain GUI.
The File menu can select all files, none, or the opposite of the current
selection, and Language > System default follows the language of your OS.

Press F1 for a short help window. The Chinese, Japanese, Spanish and Russian
texts of the app, including its help, are AI translations.

## How this project relates to mp3gain

Gain dB is a Python refactoring of the mp3gain source. It keeps the
behaviour, the command-line options and the file and tag formats of mp3gain
so that results are compatible. The tag handling and lossless gain-writing
modules are adapted from the mp3gain C sources, which are licensed under the
GNU LGPL v2.1 or later, and Gain dB as a whole uses the same license.
Loudness analysis follows the public ReplayGain specification; its filter
coefficients are standard numbers shared across independent implementations.
See [NOTICE](NOTICE) for details.

## Project status

- Version 1.x, in regular use. The command-line options follow mp3gain and
  are not expected to change.
- Every push runs the test suite on Windows, macOS and Ubuntu. On macOS and
  Ubuntu it also compares dB values, gain steps and tags with mp3gain.
- The GUI is checked on Windows and on a macOS runner; 1.7.1 was also checked
  by hand in a macOS 13 (Intel) virtual machine. The GUI has not been tried on Linux.
- Release builds are for Windows only. The macOS build command is tested on GitHub
  runners with macOS 15 and 26, on Apple Silicon and Intel, and was checked by hand
  in a macOS 26 (Intel) virtual machine. It has not been tried on a real Mac.

## Help and contributing

- Questions and bug reports: [GitHub Issues](https://github.com/metapbl/GainDB/issues).
- Pull requests are welcome. For larger changes, open an issue first to
  discuss them. Contributions are accepted under LGPL-2.1-or-later.
- Before sending a pull request, run the full test suite (it needs ffmpeg):

```
pip install -r requirements-dev.txt
python tests/_gen_fixtures.py
python -m unittest discover -s tests
```

The first command installs the test packages (it adds SciPy); the second
creates test MP3 files; the third runs every test.

## Security

Please report vulnerabilities privately through
[GitHub private vulnerability reporting](https://github.com/metapbl/GainDB/security/advisories/new),
not in a public issue.

## Credits

Gain dB is based on [mp3gain](https://sourceforge.net/projects/mp3gain/) by
Glen Sawyer, with ReplayGain analysis by David Robinson and Glen Sawyer, and
improvements by Frank Klemm and Marcel Mueller. It uses
[numpy](https://numpy.org/),
[PySide6](https://doc.qt.io/qtforpython-6/) and, as an external program,
[ffmpeg](https://ffmpeg.org/).

## License

[LGPL-2.1-or-later](LICENSE). See [NOTICE](NOTICE) for the mp3gain copyright
notices and [THIRD_PARTY_LICENSES](THIRD_PARTY_LICENSES) for dependencies.
numpy is BSD-3-Clause; PySide6 (Qt for Python) is LGPLv3. ffmpeg
is not bundled; if you distribute an ffmpeg build with this software, use an
LGPL build and follow its license terms.
