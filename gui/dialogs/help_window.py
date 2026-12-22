# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 META PUBLIC
"""gui/dialogs/help_window.py - Help window (F1).

A topic list on the left and one short topic at a time on the right. Unlike the
other dialogs it is modeless, so it can stay open while the main window is used.
Esc closes it.

i18n: strings are wrapped in tr() (context "HelpWindow"), one per paragraph.
Menu names inside <b> must match the names on screen in every language;
tests/test_gui_help.py checks this. The shortcut table is read from the actions.
"""

from __future__ import annotations

import html

from PySide6.QtCore import QSignalBlocker
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import (
    QDialog, QDialogButtonBox, QHBoxLayout, QListWidget, QTextBrowser, QVBoxLayout,
)

from gaindb import PROGNAME
from gui import theme


class HelpWindow(QDialog):
    """Modeless help window. The caller renders it again when the language changes."""

    def __init__(self, actions: list[QAction], parent=None):
        super().__init__(parent)
        self._actions = actions
        self._ffmpeg_url = ""

        self.topics = QListWidget(self)
        self.browser = QTextBrowser(self)
        self.browser.setOpenExternalLinks(True)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, self)
        buttons.rejected.connect(self.reject)

        row = QHBoxLayout()
        row.setSpacing(16)
        row.addWidget(self.topics)
        row.addWidget(self.browser, 1)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        layout.addLayout(row, 1)
        layout.addWidget(buttons)
        self.resize(640, min(440, self.screen().availableGeometry().height() - 60))

        self.topics.currentRowChanged.connect(self._show_topic)
        # Colors are fixed when the style and the HTML are set, so set them again.
        theme.notifier.changed.connect(self._show_topic)

    def render_text(self, ffmpeg_url: str) -> None:
        """Show the current language, keeping the selected topic."""
        self._ffmpeg_url = ffmpeg_url
        self.setWindowTitle(self.tr("%1 Help").replace("%1", PROGNAME))
        row = max(self.topics.currentRow(), 0)
        with QSignalBlocker(self.topics):
            self.topics.clear()
            self.topics.addItems([title for title, _body in self._pages()])
            self.topics.setCurrentRow(row)
        self.topics.ensurePolished()
        self.topics.setFixedWidth(self.topics.sizeHintForColumn(0)
                                  + 2 * self.topics.frameWidth() + 24)
        self._show_topic()

    def _show_topic(self, _row: int = 0) -> None:
        title, body = self._pages()[self.topics.currentRow()]
        self.browser.setStyleSheet(
            theme.qss("QTextBrowser { background: @surface; border: none; }"))
        self.browser.setHtml(f"<h3>{html.escape(title)}</h3>{body}")

    def _shortcut_table(self) -> str:
        rows = [(a.shortcut().toString(QKeySequence.SequenceFormat.NativeText),
                 a.text().rstrip(".")) for a in self._actions if a.isVisible()]
        # Delete is handled by the file table, not by an action.
        rows.append(("Delete", self.tr("Remove the selected files from the list")))
        return "<table cellpadding='2'>" + "".join(
            f"<tr><td><b>{html.escape(key)}</b>&nbsp;&nbsp;&nbsp;</td>"
            f"<td>{html.escape(text)}</td></tr>" for key, text in rows) + "</table>"

    def _pages(self) -> list[tuple[str, str]]:
        """(title, HTML body) of every topic in the current language."""
        def paragraphs(*texts: str) -> str:
            return "".join(f"<p>{text}</p>" for text in texts)

        return [
            (self.tr("Quick start"), paragraphs(
                self.tr("Add MP3s with <b>Add Files</b> or <b>Add Folder</b>, or drag them "
                        "onto the window. Check the current volume with <b>Track "
                        "Analysis</b>, then change it with <b>Track Gain</b>."),
                self.tr("If files are selected, only those are processed; otherwise the "
                        "whole list is. Undoing, clearing analysis and removing tags need "
                        "a selection."),
                self.tr("Double-click a file to play it in your default app."))),
            (self.tr("Track Analysis and Track Gain"), paragraphs(
                self.tr("<b>Track Analysis</b> measures the volume of each file and shows "
                        "the change needed to reach the target volume. Files are not "
                        "changed."),
                self.tr("<b>Track Gain</b> brings each file to the target volume on its "
                        "own. Files are changed. Good for songs from different places."),
                self.tr("If you choose a gain without analyzing, files are analyzed first."))),
            (self.tr("Album Analysis and Album Gain"), paragraphs(
                self.tr("<b>Album Analysis</b> measures the volume of a whole album and "
                        "shows the change the album needs. Files are not changed."),
                self.tr("<b>Album Gain</b> changes every song of an album by the same "
                        "amount. Files are changed. Songs keep their volume differences."),
                self.tr("Each folder is one album. Turn off <b>Each folder is album</b> in "
                        "Options to treat all the files as one album."))),
            (self.tr("Constant Gain"), paragraphs(
                self.tr("<b>Apply Constant Gain</b> raises or lowers files by a fixed "
                        "amount, without analysis. Files are changed. One step is 1.5 dB, "
                        "and it can be applied to one channel only."))),
            (self.tr("Maximizing features"), paragraphs(
                self.tr("Turn on <b>Enable \"Maximizing\" features</b> in Options to show "
                        "the menu items and column for raising files as far as they can go "
                        "without clipping."),
                self.tr("Applying them changes the files. This does not make volumes even, "
                        "so files can still differ in volume afterwards."))),
            (self.tr("Clipping marks"), paragraphs(
                self.tr("The <b>clip mark</b> means the sound is expected to distort if the "
                        "gain is applied. The <b>? mark</b> means it may distort."),
                self.tr("Turn on <b>Don't clip when doing Track Gain</b> in Options to lower "
                        "Track Gain so that no clipping occurs."))),
            (self.tr("Undo and tags"), paragraphs(
                self.tr("Files are not re-encoded, so sound quality is not reduced. You can "
                        "reverse volume changes with <b>Undo Gain Changes</b>."),
                self.tr("The undo information is stored in the file's tag. Right-clicking a "
                        "file and choosing <b>Remove Tags from Files</b> deletes it too, and "
                        "the changes can no longer be undone."),
                self.tr("Turn on <b>Re-calculate (do not read tags)</b> in Options to ignore "
                        "stored values and analyze files again."))),
            (self.tr("Installing ffmpeg"), paragraphs(
                self.tr("Analysis needs ffmpeg. It is not included with Gain dB, so install "
                        "it separately.")
                + f' <a href="{self._ffmpeg_url}">' + self.tr("How to install ffmpeg") + "</a>")),
            (self.tr("Keyboard shortcuts"), self._shortcut_table()),
        ]
