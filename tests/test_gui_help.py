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
        browser = self.win._help_window.browser
        self.assertIn("README.md#", browser.toHtml())
        self.win._current_language = "ko"
        install_translator(self.app, "ko")
        self.app.processEvents()
        self.assertIn("기본 순서", browser.toPlainText())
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
    HEADINGS = ("Basic steps", "Analysis and Gain", "Other features", "Options",
                "Marks in the clipping columns", "Good to know")
    NAMES = ("Analysis", "Add Files", "Add Folder", "Track Analysis", "Album Analysis",
             "Track Gain", "Album Gain", "Apply Constant Gain...",
             "Enable \"Maximizing\" features", "Each folder is album",
             "Don't clip when doing Track Gain", "Re-calculate (do not read tags)",
             "Undo Gain Changes", "Remove Tags from Files")

    def test_names_match_screen_and_page_fits_in_every_language(self):
        from PySide6.QtCore import QCoreApplication
        from gui.dialogs.help_window import HelpWindow
        from gui.i18n import LANGUAGES, install_translator
        self.addCleanup(install_translator, self.app, "en")
        tr = QCoreApplication.translate
        for lang in LANGUAGES:
            with self.subTest(lang=lang):
                self.assertEqual(install_translator(self.app, lang), lang)
                window = HelpWindow()
                self.addCleanup(window.deleteLater)
                window.render_text("https://example.invalid/")
                window.show()
                self.app.processEvents()
                page = window._html()
                self.assertEqual(re.findall(r"<h3>(.*?)</h3>", page),
                                 [tr("HelpWindow", h) for h in self.HEADINGS])
                bold = {html.unescape(b) for b in re.findall(r"<b>(.*?)</b>", page)}
                on_screen = {tr("MainWindow", n).rstrip(".") for n in self.NAMES}
                self.assertEqual(on_screen - bold, set())
                # 화면 이름이 아닌 굵은 글씨는 Gain, clip 표시, ? 표시 셋뿐이다.
                self.assertEqual(len(bold - on_screen), 3, bold - on_screen)
                self.assertEqual(window.browser.horizontalScrollBar().maximum(), 0)
                window.close()


if __name__ == "__main__":
    unittest.main()
