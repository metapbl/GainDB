#!/bin/bash
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 META PUBLIC
#
# Builds GainDB.app on this Mac and puts it in the Applications folder (PRD F13).
#   curl -fsSL https://raw.githubusercontent.com/metapbl/GainDB/main/tools/build_macos.sh | bash
# It builds the latest release, or the current folder if that is a GainDB source folder.
# Run it again to update the app.
set -euo pipefail

REPO=https://github.com/metapbl/GainDB
PYTHON_VERSION=3.13.17
PYINSTALLER_VERSION=6.22.3
# Change the version and both SHA-256 values together.
FFMPEG_VERSION=9.1
FFMPEG_SHA256=9962f7b3c01af9ac89673c91df9ef998343a280ac0857c295e2d2a301820598a
FFPROBE_SHA256=fe81b028c213d6387a5c6b315692b3ceddcd31eb6dae55bbcae257a862573918

work=
step=

say() { step=$1; printf '\n==> %s\n' "$1"; }
die() { step=; printf '\nError: %s\n' "$1" >&2; exit 1; }

cleanup() {
    code=$?
    if [ -n "$work" ]; then rm -rf "$work"; fi
    if [ "$code" -ne 0 ] && [ -n "$step" ]; then
        printf '\nError: failed at "%s". An installed GainDB.app was not changed.\n' "$step" >&2
    fi
}

# The folders where the app looks for ffmpeg when it is opened from Finder (gaindb/decode.py).
have_ffmpeg() {
    for dir in /opt/homebrew/bin /usr/local/bin; do
        if [ -x "$dir/ffmpeg" ] && [ -x "$dir/ffprobe" ]; then return 0; fi
    done
    return 1
}

install_ffmpeg_tool() {     # name, SHA-256 of the zip file
    if [ -e "/usr/local/bin/$1" ]; then return 0; fi
    # The site answers 429 when it is asked too often; curl then waits and tries again.
    curl -fL --retry 6 --retry-max-time 300 -o "$work/$1.zip" "https://evermeet.cx/ffmpeg/$1-$FFMPEG_VERSION.zip"
    echo "$2  $work/$1.zip" | shasum -a 256 -c - >/dev/null 2>&1 \
        || die "The downloaded $1 is not the file this script expects, so it was not installed."
    unzip -oq "$work/$1.zip" -d "$work"
}

find_python() {
    for name in python3.13 python3.14 python3.15; do
        if command -v "$name"; then return 0; fi
    done
    return 1
}

main() {
    [ "$(uname -s)" = Darwin ] || die "This script is for macOS."
    [ "$(sw_vers -productVersion | cut -d. -f1)" -ge 15 ] || die "macOS 15 or later is required."
    ! pgrep -xq GainDB || die "Quit GainDB first, then run this again."

    export PATH="$PATH:/opt/homebrew/bin:/usr/local/bin"
    if [ "$(uname -m)" = arm64 ] && ! have_ffmpeg && ! command -v brew >/dev/null; then
        die "Install Homebrew from https://brew.sh first (it provides ffmpeg), then run this again."
    fi

    trap cleanup EXIT
    work=$(mktemp -d)

    if ! xcode-select -p >/dev/null 2>&1; then
        say "Installing Apple's Command Line Tools: click Install in the window that opens"
        echo "If you closed that window, press Ctrl+C and run this again."
        xcode-select --install || true
        until xcode-select -p >/dev/null 2>&1; do sleep 10; done
    fi

    if ! have_ffmpeg; then
        say "Installing ffmpeg"
        if [ "$(uname -m)" = arm64 ]; then
            brew install ffmpeg
        else        # Homebrew has no ready-made ffmpeg for Intel
            install_ffmpeg_tool ffmpeg "$FFMPEG_SHA256"
            install_ffmpeg_tool ffprobe "$FFPROBE_SHA256"
            echo "Enter your Mac password if asked."
            sudo mkdir -p /usr/local/bin
            for tool in ffmpeg ffprobe; do
                if [ -f "$work/$tool" ]; then sudo install -m 755 "$work/$tool" /usr/local/bin/; fi
            done
        fi
    fi

    if ! python=$(find_python); then
        say "Installing Python $PYTHON_VERSION"
        curl -fL -o "$work/python.pkg" \
            "https://www.python.org/ftp/python/$PYTHON_VERSION/python-$PYTHON_VERSION-macos11.pkg"
        signature=$(pkgutil --check-signature "$work/python.pkg") \
            || die "The Python installer has no valid signature."
        case $signature in
            *"Developer ID Installer: Python Software Foundation"*) ;;
            *) die "The Python installer is not signed by the Python Software Foundation." ;;
        esac
        echo "Enter your Mac password if asked."
        sudo installer -pkg "$work/python.pkg" -target /
        python=/Library/Frameworks/Python.framework/Versions/3.13/bin/python3.13
    fi

    if [ -f GainDB.spec ]; then
        src=$PWD
    else
        say "Downloading the latest release of GainDB"
        tag=$(curl -fsSLI -o /dev/null -w '%{url_effective}' "$REPO/releases/latest")
        tag=${tag##*/}
        curl -fL "$REPO/archive/refs/tags/$tag.tar.gz" | tar xz -C "$work"
        src=$work/GainDB-${tag#v}
    fi
    cd "$src"

    say "Installing the libraries (a few minutes)"
    "$python" -m venv "$work/venv"
    # Pillow turns the PNG icon into a macOS icon during the build.
    "$work/venv/bin/pip" install --disable-pip-version-check -r requirements.txt "pyinstaller==$PYINSTALLER_VERSION" pillow

    say "Building GainDB.app"
    "$work/venv/bin/pyinstaller" --noconfirm --log-level WARN \
        --distpath "$work/dist" --workpath "$work/build" GainDB.spec

    say "Copying GainDB.app"
    dest=/Applications
    [ -w "$dest" ] || dest=$HOME/Applications
    mkdir -p "$dest"
    rm -rf "$dest/.GainDB.app.new"
    ditto "$work/dist/GainDB.app" "$dest/.GainDB.app.new"
    # Checked again: the app may have been opened during the build.
    ! pgrep -xq GainDB || die "Quit GainDB first, then run this again."
    # Move the old app aside and delete it last, so a failure can put it back.
    old=$(mktemp -d "$dest/.GainDB.old.XXXXXX")
    if [ -e "$dest/GainDB.app" ]; then mv "$dest/GainDB.app" "$old/"; fi
    if ! mv "$dest/.GainDB.app.new" "$dest/GainDB.app"; then
        if [ -e "$old/GainDB.app" ]; then mv "$old/GainDB.app" "$dest/"; fi
        false
    fi
    say "Done: $dest/GainDB.app"
    step=   # The new app is in place, so a failure from here on must not say it was not changed.
    rm -rf "$old" || echo "The old app could not be deleted: $old"
    open "$dest/GainDB.app" || die "GainDB.app was installed but could not be opened. Open it from $dest."
}

# Called on the last line, so a download that was cut off runs nothing.
main </dev/null
