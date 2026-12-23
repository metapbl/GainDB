# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 META PUBLIC
"""gui/dialogs/help_window.py - Help window (F1, Cmd+? on macOS).

A topic list on the left and one short topic at a time on the right. Unlike the
other dialogs it is modeless, so it can stay open while the main window is used.
Esc closes it.

i18n: strings are wrapped in tr() (context "HelpWindow"), one per paragraph.
Menu names inside <b> must match the names on screen in every language;
tests/test_gui_help.py checks this. The shortcut table is read from the actions.
"""

from __future__ import annotations

import html
import math

from PySide6.QtCore import QSignalBlocker
from PySide6.QtGui import QAction, QKeySequence, QTextDocument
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
        self._buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, self)
        self._buttons.rejected.connect(self.reject)

        self._row = QHBoxLayout()
        self._row.setSpacing(16)
        self._row.addWidget(self.topics)
        self._row.addWidget(self.browser, 1)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        layout.addLayout(self._row, 1)
        layout.addWidget(self._buttons)
        self.resize(720, 440)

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
        self._fit_height()

    def _fit_height(self) -> None:
        """Make the window tall enough that no topic scrolls, within the screen."""
        # Sizes come from the layout values: hidden widgets have no real size yet.
        margins = self.layout().contentsMargins()
        doc = QTextDocument()
        doc.setDefaultFont(self.browser.font())
        doc.setTextWidth(self.width() - margins.left() - margins.right()
                         - self._row.spacing() - self.topics.width())
        tallest = 0
        for title, body in self._pages():
            doc.setHtml(self._page_html(title, body))
            tallest = max(tallest, math.ceil(doc.size().height()))
        height = (tallest + margins.top() + margins.bottom() + self.layout().spacing()
                  + self._buttons.sizeHint().height())
        limit = self.screen().availableGeometry().height() - 60
        self.resize(self.width(), min(max(height, self.height()), limit))

    def _show_topic(self, _row: int = 0) -> None:
        title, body = self._pages()[self.topics.currentRow()]
        self.browser.setStyleSheet(
            theme.qss("QTextBrowser { background: @surface; border: none; padding: 0; }"))
        self.browser.setHtml(self._page_html(title, body))

    @staticmethod
    def _page_html(title: str, body: str) -> str:
        return f"<h3>{html.escape(title)}</h3>{body}"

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
                "<br>".join((
                    self.tr("1. Add MP3s with <b>Add Files</b> or <b>Add Folder</b>. You can "
                            "also drag them onto the window."),
                    self.tr("2. Choose <b>Track Analysis</b> to see the current volume and "
                            "the change needed. Files are not changed."),
                    self.tr("3. Choose <b>Track Gain</b> to bring every song to the target "
                            "volume. This changes the files."))),
                self.tr("To keep the original volume differences between the songs of an "
                        "album, use <b>Album Analysis</b> and <b>Album Gain</b> instead."),
                self.tr("If files are selected, only those are processed; otherwise the whole "
                        "list is. Undoing, clearing analysis and removing tags need a "
                        "selection."),
                self.tr("Double-click a file to play it in your default app, so you can hear "
                        "it before and after a change."))),
            (self.tr("Target volume"), paragraphs(
                self.tr("The <b>Target Volume</b> is the volume that Track Gain and Album "
                        "Gain aim for. It is 89 dB by default and can be set from 75 to 105. "
                        "Higher values are louder."),
                self.tr("Higher values also make clipping, which distorts the sound, more "
                        "likely. Start with 89 dB, and check the clipping columns if you "
                        "raise it."),
                self.tr("When you change the target, the values of analyzed files are "
                        "recalculated at once. You do not need to analyze again, and files "
                        "are not changed until you apply a gain."))),
            (self.tr("Reading the columns"), paragraphs(
                self.tr("<b>Volume</b> is the current volume of the file, and <b>Track "
                        "Gain</b> is the change needed to reach the target. For example, if "
                        "the volume is 95.0 and the target is 89, Track Gain is -6.0."),
                self.tr("<b>Album Volume</b> and <b>Album Gain</b> are the same values for "
                        "the whole album. <b>clipping</b> and <b>clip(Album)</b> show whether "
                        "the sound would distort if that gain were applied."),
                self.tr("<b>Curr Max Amp</b> is the level of the loudest sound in the file. "
                        "Above 32767, the file clips even as it is now."),
                self.tr("Empty cells mean that the file has not been analyzed yet. The album "
                        "columns are filled in only after Album Analysis. In an analyzed "
                        "file, an empty clipping column means that there is no clipping."),
                self.tr("If Track Gain or Album Gain was applied to a file before, its track "
                        "columns are filled in from the stored values when you add it."))),
            (self.tr("Track Analysis and Track Gain"), paragraphs(
                self.tr("<b>Track Analysis</b> measures the volume of each file and shows the "
                        "change needed to reach the target volume. Files are not changed."),
                self.tr("<b>Track Gain</b> brings each file to the target volume on its own. "
                        "Files are changed. Good for songs from different places and for "
                        "mixed playlists."),
                self.tr("Volume changes in steps of 1.5 dB, so the result can differ slightly "
                        "from the target."),
                self.tr("If you choose a gain without analyzing, files are analyzed first."))),
            (self.tr("Album Analysis and Album Gain"), paragraphs(
                self.tr("<b>Album Analysis</b> measures the volume of a whole album and shows "
                        "the change the album needs. Files are not changed."),
                self.tr("<b>Album Gain</b> changes every song of an album by the same amount. "
                        "Files are changed. Quiet songs stay quiet and loud songs stay loud, "
                        "which suits listening to an album in order."),
                self.tr("Each folder is one album. To process an album split into folders "
                        "such as CD1 and CD2 as one, turn off <b>Each folder is album</b> in "
                        "Options and select only the files of that album."),
                self.tr("If you select only some songs of an album, only those are used in "
                        "the calculation. It is best to select the whole album."))),
            (self.tr("Constant Gain"), paragraphs(
                self.tr("<b>Apply Constant Gain</b> raises or lowers the volume by a fixed "
                        "amount, without analysis. Files are changed. Use it to make files a "
                        "little louder or quieter without aiming for the target."),
                self.tr("One step is 1.5 dB, and you can change up to 8 steps (12 dB) at a "
                        "time."),
                self.tr("It can also be applied to the left or right channel only. Mono and "
                        "joint stereo files cannot be changed on one side, so they are shown "
                        "as failed."))),
            (self.tr("Maximizing features"), paragraphs(
                self.tr("Turn on <b>Enable \"Maximizing\" features</b> in Options to show the "
                        "menu items for raising files as far as they can go without clipping, "
                        "and the <b>Max Noclip Gain</b> column."),
                self.tr("<b>Apply Max No-clip Gain for Each file</b> takes each file to its "
                        "own limit. <b>Apply Max No-clip Gain for Album</b> changes every "
                        "song of an album by the same amount. Both change the files."),
                self.tr("<b>Max No-clip analysis</b> leaves the sound as it is and stores the "
                        "value it finds in the file's tag."),
                self.tr("This does not make volumes even. Files can still sound louder or "
                        "quieter than each other afterwards, so use Track Gain or Album Gain "
                        "to even them out."))),
            (self.tr("Clipping marks"), paragraphs(
                self.tr("Clipping is distortion that occurs when sound goes over the highest "
                        "level a file can hold. The more you raise the volume, the more "
                        "likely it is."),
                self.tr("The <b>clip mark</b> means the sound is expected to distort if the "
                        "gain is applied. The <b>? mark</b> means it may distort."),
                self.tr("If you see a mark, lower the target volume. The marks are "
                        "recalculated at once."),
                self.tr("Turn on <b>Don't clip when doing Track Gain</b> in Options to lower "
                        "Track Gain so that no clipping occurs. Such files can stay quieter "
                        "than the target. It does not affect Album Gain."))),
            (self.tr("Undo and tags"), paragraphs(
                self.tr("MP3s are not re-encoded; only the volume values inside the file "
                        "change, so sound quality is not reduced. To reverse volume changes, "
                        "select the files and choose <b>Undo Gain Changes</b>. Even after "
                        "several changes, one undo returns to the original volume."),
                self.tr("Applying a gain stores the undo information in the file's tag. Track "
                        "Gain and Album Gain store the analysis values too. They remain after "
                        "you close the program or move the file. Values that were only "
                        "analyzed are not stored and are lost when you close the program."),
                self.tr("Right-clicking a file and choosing <b>Remove Tags from Files</b> "
                        "deletes this information too. The volume stays changed and can no "
                        "longer be undone, so undo first if you want the original back."),
                self.tr("Turn on <b>Re-calculate (do not read tags)</b> in Options to analyze "
                        "files added after that again instead of using their stored values."))),
            (self.tr("If something goes wrong"), paragraphs(
                self.tr("The path of a file that could not be processed is shown in red. "
                        "Point at it to see the reason. The other files are still processed."),
                self.tr("To stop a task, press <b>Cancel</b>. Files already finished stay "
                        "changed, and you can undo them."),
                self.tr("<b>Logs</b> in Options can save errors, analysis results and gain "
                        "changes to files."))),
            (self.tr("Installing ffmpeg"), paragraphs(
                self.tr("Measuring volume needs ffmpeg, a free program. It is not included "
                        "with Gain dB, so install it separately.")
                + f' <a href="{self._ffmpeg_url}">' + self.tr("How to install ffmpeg") + "</a>",
                self.tr("If it is still not found after you install it, close Gain dB and "
                        "open it again."),
                self.tr("Constant Gain, undo and removing tags work without ffmpeg."))),
            (self.tr("Keyboard shortcuts"), self._shortcut_table()),
        ]
