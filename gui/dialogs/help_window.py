# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 META PUBLIC
"""gui/dialogs/help_window.py - Help window (F1).

One scrolling page that briefly explains the features. Unlike the other dialogs
it is modeless, so it can stay open while the main window is used. Esc closes it.

i18n: strings are wrapped in tr() (context "HelpWindow"), one per paragraph or
list item. Menu and column names inside <b> must match the names on screen in
every language; tests/test_gui_help.py checks this.
"""

from __future__ import annotations

from PySide6.QtWidgets import QDialog, QTextBrowser, QVBoxLayout

from gaindb import PROGNAME
from gui import theme


def _list(tag: str, *items: str) -> str:
    return f"<{tag}>" + "".join(f"<li>{item}</li>" for item in items) + f"</{tag}>"


class HelpWindow(QDialog):
    """Modeless help window. The caller renders it again when the language changes."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._ffmpeg_url = ""
        self.browser = QTextBrowser(self)
        self.browser.setOpenExternalLinks(True)
        layout = QVBoxLayout(self)
        layout.addWidget(self.browser)
        # Tall enough for the whole page in most languages, but never taller than the screen.
        self.resize(600, min(720, self.screen().availableGeometry().height() - 60))
        # Link colors are fixed when the HTML is set, so set it again on a theme change.
        theme.notifier.changed.connect(self._render)

    def render_text(self, ffmpeg_url: str) -> None:
        """Show the page in the current language, linking to that language's ffmpeg guide."""
        self._ffmpeg_url = ffmpeg_url
        self._render()

    def _render(self) -> None:
        self.setWindowTitle(self.tr("%1 Help").replace("%1", PROGNAME))
        bar = self.browser.verticalScrollBar()
        position = bar.value()
        self.browser.setHtml(self._html())
        bar.setValue(position)

    def _html(self) -> str:
        return "".join((
            "<h3>", self.tr("Basic steps"), "</h3>",
            _list(
                "ol",
                self.tr("Add MP3s with <b>Add Files</b> or <b>Add Folder</b>."),
                self.tr("Use <b>Analysis</b> to see the current volume and the change "
                        "needed."),
                self.tr("Use <b>Gain</b> to change the volume."),
            ),

            "<h3>", self.tr("Analysis and Gain"), "</h3>",
            _list(
                "ul",
                self.tr("<b>Track Analysis</b>: measures the volume of each file and shows "
                        "the change needed to reach the target volume. Files are not "
                        "changed."),
                self.tr("<b>Track Gain</b>: brings each file to the target volume on its "
                        "own. Files are changed. Good for songs from different places."),
                self.tr("<b>Album Analysis</b>: measures the volume of a whole album and "
                        "shows the change the album needs. Files are not changed."),
                self.tr("<b>Album Gain</b>: changes every song of an album by the same "
                        "amount. Files are changed. Songs keep their volume differences."),
                self.tr("If you choose a gain without analyzing, files are analyzed first."),
            ),

            "<h3>", self.tr("Other features"), "</h3>",
            _list(
                "ul",
                self.tr("<b>Apply Constant Gain</b>: raises or lowers files by a fixed "
                        "amount, without analysis. One step is 1.5 dB."),
                self.tr("<b>Enable \"Maximizing\" features</b>: shows the menu items and "
                        "column for raising files as far as they can go without clipping. "
                        "This does not make volumes even."),
            ),

            "<h3>", self.tr("Options"), "</h3>",
            _list(
                "ul",
                self.tr("<b>Each folder is album</b>: turn it off to treat all the files "
                        "as one album."),
                self.tr("<b>Don't clip when doing Track Gain</b>: lowers Track Gain so that "
                        "no clipping occurs."),
                self.tr("<b>Re-calculate (do not read tags)</b>: ignores the values stored "
                        "in files and analyzes them again."),
            ),

            "<h3>", self.tr("Marks in the clipping columns"), "</h3>",
            _list(
                "ul",
                self.tr("<b>clip mark</b>: the sound is expected to distort if the gain is "
                        "applied."),
                self.tr("<b>? mark</b>: the sound may distort."),
            ),

            "<h3>", self.tr("Good to know"), "</h3>",
            _list(
                "ul",
                self.tr("If files are selected, only those are processed; otherwise the "
                        "whole list is."),
                self.tr("Sound quality is not reduced, and <b>Undo Gain Changes</b> can "
                        "reverse the changes."),
                self.tr("<b>Remove Tags from Files</b> also deletes the undo information."),
                self.tr("Analysis needs ffmpeg.")
                + f' <a href="{self._ffmpeg_url}">' + self.tr("How to install ffmpeg") + "</a>",
                self.tr("Point at a menu item to see its description."),
            ),
        ))
