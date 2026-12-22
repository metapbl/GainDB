# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 META PUBLIC
"""도움말 창·F1·메뉴 툴팁(F12, offscreen)."""

from __future__ import annotations

import html
import re
import unittest
from unittest import mock

from tests.test_gui_window import WindowTestBase


class HelpWindowTest(WindowTestBase):
    def setUp(self) -> None:
        super().setUp()
        self.win.show()
        self.win.activateWindow()
        self.app.processEvents()
        self.addCleanup(self.win.hide)

    def f1(self, widget=None) -> None:
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest
        QTest.keyClick(widget or self.win, Qt.Key.Key_F1)
        self.app.processEvents()

    def test_f1_opens_one_modeless_window(self):
        from gui.dialogs.help_window import HelpWindow
        self.f1()
        help_window = self.win._help_window
        self.assertTrue(help_window.isVisible())
        self.assertFalse(help_window.isModal())
        self.win.activateWindow()
        self.f1()
        self.assertEqual(self.win.findChildren(HelpWindow), [help_window])
        actions = self.win.menu_help.actions()
        self.assertEqual(actions[0].text(), "Gain dB Help")
        self.assertTrue(actions[1].isSeparator())
        self.assertIs(actions[2], self.win.act_about)

    def test_help_opens_while_busy(self):
        with mock.patch.object(self.win, "_is_busy", return_value=True):
            self.win._update_action_states()
            self.assertFalse(self.win.act_analyze.isEnabled())
            self.f1()
        self.assertTrue(self.win._help_window.isVisible())

    def test_f1_ignored_while_dialog_open(self):
        from PySide6.QtWidgets import QDialog
        dialog = QDialog(self.win)
        dialog.setModal(True)
        dialog.show()
        dialog.activateWindow()
        self.app.processEvents()
        self.f1(dialog)
        self.assertIsNone(self.win._help_window)
        dialog.close()

    def test_language_and_theme_change_while_open(self):
        from gui import theme
        from gui.i18n import install_translator
        self.addCleanup(install_translator, self.app, "en")
        self.f1()
        topics, browser = self.win._help_window.topics, self.win._help_window.browser
        self.assertEqual(topics.currentRow(), 0)
        topics.setCurrentRow(10)
        self.assertIn("README.md#", browser.toHtml())
        self.win._current_language = "ko"
        install_translator(self.app, "ko")
        self.app.processEvents()
        self.assertEqual(topics.currentRow(), 10)
        self.assertIn("ffmpeg 설치\n", browser.toPlainText())
        self.assertIn("README.ko.md#", browser.toHtml())
        self.assertEqual(self.win._help_window.windowTitle(), "Gain dB 도움말")
        with mock.patch.object(browser, "setHtml") as set_html:
            theme.notifier.changed.emit()
        set_html.assert_called_once()

    def test_esc_and_main_window_close(self):
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest
        self.f1()
        help_window = self.win._help_window
        QTest.keyClick(help_window.browser, Qt.Key.Key_Escape)
        self.assertFalse(help_window.isVisible())
        self.assertTrue(self.win.isVisible())
        self.win.activateWindow()  # offscreen 은 주 창으로 포커스를 돌려주지 않는다
        self.app.processEvents()
        self.f1()
        self.assertTrue(help_window.isVisible())
        self.win.close()
        self.assertFalse(help_window.isVisible())

    def test_menu_shows_existing_tips(self):
        win = self.win
        for menu in (win.menu_file, win.menu_analysis, win.menu_modify,
                     win.menu_options, win.menu_help):
            self.assertTrue(menu.toolTipsVisible(), menu.title())


class HelpTextTest(WindowTestBase):
    NAMES = ("Add Files", "Add Folder", "Track Analysis", "Album Analysis",
             "Track Gain", "Album Gain", "Apply Constant Gain...",
             "Enable \"Maximizing\" features", "Each folder is album",
             "Don't clip when doing Track Gain", "Re-calculate (do not read tags)",
             "Undo Gain Changes", "Remove Tags from Files", "Target Volume:",
             "Apply Max No-clip Gain for Each file", "Apply Max No-clip Gain for Album",
             "Cancel", "Logs...")
    COLUMNS = ("Volume", "Track Gain", "Album Volume", "Album Gain", "clipping",
               "clip(Album)", "Curr Max Amp", "Max Noclip Gain")

    def test_names_match_screen_and_topics_fit_in_every_language(self):
        from PySide6.QtCore import QCoreApplication
        from gui.i18n import LANGUAGES, install_translator
        self.addCleanup(install_translator, self.app, "en")
        with mock.patch.object(self.mw.QMessageBox, "information"):
            self.win.act_maximizing.setChecked(True)  # 단축키 표가 가장 길 때
        self.win.act_help.trigger()
        window = self.win._help_window
        self.addCleanup(window.close)
        limit = window.screen().availableGeometry().height() - 60
        for lang in LANGUAGES:
            with self.subTest(lang=lang):
                self.assertEqual(install_translator(self.app, lang), lang)
                self.win._retranslate_ui()
                pages = window._pages()
                self.assertEqual([window.topics.item(i).text()
                                  for i in range(window.topics.count())],
                                 [title for title, _body in pages])
                text = "".join(body for _title, body in pages[:-1])
                bold = {html.unescape(b) for b in re.findall(r"<b>(.*?)</b>", text)}
                on_screen = {QCoreApplication.translate("MainWindow", n).rstrip(".:：")
                             for n in self.NAMES}
                on_screen |= {QCoreApplication.translate("FileTableModel", n)
                              for n in self.COLUMNS}
                self.assertEqual(on_screen - bold, set())
                # 화면 이름이 아닌 굵은 글씨는 clip 표시, ? 표시 둘뿐이다.
                self.assertEqual(len(bold - on_screen), 2, bold - on_screen)
                self.assertEqual(window.topics.horizontalScrollBar().maximum(), 0)
                for row in range(window.topics.count()):
                    window.topics.setCurrentRow(row)
                    self.assertIn(pages[row][0], window.browser.toPlainText())
                    self.assertEqual(window.browser.horizontalScrollBar().maximum(), 0)
                    # 오프스크린 상자 글꼴은 넓어서 창이 화면 높이 한계에 닿을 수 있다 (T24).
                    if window.height() < limit:
                        self.assertEqual(window.browser.verticalScrollBar().maximum(), 0)

    def test_shortcut_table_follows_actions(self):
        self.win.act_help.trigger()
        window = self.win._help_window
        self.addCleanup(window.close)
        window.topics.setCurrentRow(window.topics.count() - 1)
        shown = window.browser.toPlainText()
        self.assertIn(self.win.act_gain.text(), shown)
        self.assertNotIn(self.win.act_max_noclip_each.text(), shown)
        with mock.patch.object(self.mw.QMessageBox, "information"):
            self.win.act_maximizing.setChecked(True)
        self.assertEqual(window.browser.verticalScrollBar().maximum(), 0)
        self.assertIn(self.win.act_max_noclip_each.text(), window.browser.toPlainText())


class DoubleClickTest(WindowTestBase):
    def test_double_click_plays_file(self):
        """도움말에 적은 더블클릭 재생."""
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest
        table = self.win.table
        with mock.patch.object(self.mw, "open_with_default_app") as play, \
                mock.patch.object(self.mw.os.path, "exists", return_value=True):
            pos = table.visualRect(table.model().index(1, 0)).center()
            QTest.mouseClick(table.viewport(), Qt.MouseButton.LeftButton, pos=pos)
            QTest.mouseDClick(table.viewport(), Qt.MouseButton.LeftButton, pos=pos)
        play.assert_called_once_with("b.mp3")


if __name__ == "__main__":
    unittest.main()
