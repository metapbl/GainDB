# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 META PUBLIC
r"""gui/main_window.py — 메인 창(8단계: Track + Album, 태그 스캔·분석·게인·팝업).

메인 창의 화면 구성·동작을 관찰해 작성했다. 파일/폴더 추가(버튼 +
드래그앤드롭)·Clear·헤더 클릭 자연 정렬·Delete 키 선택 삭제·더블클릭 재생에
더해, 파일 추가 시 태그를 백그라운드 워커로 읽어 표시하고, Track/Album 의
Analysis 와 Gain 을 QThread 워커로 연결한다. 우클릭 팝업으로 Clear Analysis·
Undo·Remove Tags·Play 를 제공한다.

다국어(6개 언어): Language 메뉴로 언어를 고른다(QActionGroup
상호배타). 선택 시 gui.i18n.save_language 로 영속화하고 install_translator 로
즉시 전환한다(Qt 가 LanguageChange 이벤트를 흘리면 changeEvent 가
_retranslate_ui 를 불러 정적 UI 문자열을 다시 tr() 한다). 화면 문자열만 tr()
대상이고, 로그 파일·에러 메시지는 영문 고정이다(합의) — 로그는 사람이 나중에
검색·공유하는 기록이라 CLI 영문 정책과 일관시킨다. 동적 상태바 문구는 문장
단위로 tr() 하고 값은 _fill 로 채운다(작업 중 언어 변경은 드물고, 다음 갱신 때
새 언어로 나오므로 실용적 균형 — 정적 UI 는 완전 즉시 전환).

로그: Options → Logs... 로 Error/Analysis/Change 로그 경로·on/off 를 설정한다
(gui/logging.py + gui/dialogs/logs_dialog.py). 각 워커 완료 슬롯에서 이미
보유한 결과 객체를 그대로 포맷해 파일에 append 한다(코어 직접 결과라 stdout
파싱이 필요 없어 단순하다). 로그 실패는 _safe_log 가 잡아 상태바로만 안내하고
본작업을 막지 않는다.

트레이: Options → "Minimize to tray" 체크 시, 창을 최소화하면 창을 숨기고
시스템 트레이 아이콘을 띄운다(changeEvent 로 WindowMinimized 감지). 트레이
아이콘 좌클릭/더블클릭은 창 복원, 우클릭은 팝업(Restore/Exit)이다. X(닫기)는
실제 종료다(트레이로 보내지 않음). macOS 는 창을 Dock 으로 최소화하는 OS
관례가 있어 "자동 최소화→트레이"만 비활성하고 트레이 아이콘·메뉴 자체는
동작한다(플랫폼 가드). 옵션 상태는 QSettings 에 tray/minimize_to_tray 로
영속화한다(로그 설정과 같은 매체).

메뉴바 + 툴바 공존. Track 액션의 QAction 을 메뉴에도 재사용해 단축키·enabled
관리를 한 곳으로 통일한다. Album 은 신규 QAction(Album Analysis=Ctrl+U /
Album Gain=Ctrl+B / Each folder is album 체크).

Album 배선의 핵심 원칙(지난 실패 예방): Album 워커의 시그널 중 Track 과 의미가
같은 것(current/progress/file_progress/row_done/failed/done)은 검증된 기존
슬롯을 그대로 재사용한다. 이로써 "분석 카운트 0 고정"(row_done 슬롯이 카운트를
올림)과 "진행바 튐"(progress 슬롯이 완료 곡 수 base 를 갱신)이 구조적으로
발생하지 않는다. Album 고유 시그널(row_raw/album_done)만 새 슬롯을 단다.

씨앗 재사용(_album_raws): Album Analysis 로 모은 곡별 원재료(histogram 포함)를
Album Gain 이 재사용해 이중 디코딩을 막는다. 파일 목록이 바뀌면(add/remove/
clear) 앨범 그룹 구성이 달라지므로 _album_raws 를 통째로 비운다(부분 무효화보다
정확 — 앨범 dB 는 그룹 전체에 의존). target(목표 dB) 변경은 raw 의 track_db·
histogram 에 영향이 없어 씨앗을 유지한다(표시만 recompute).

태그 스캔 워커화(대량 추가 프리징 해소): 파일 추가 시 행은 메인에서 즉시 만들고
(빈칸 상태로 목록에 바로 보임), 태그는 TagScanWorker 가 백그라운드로 채운다.
스캔 진행 중에는 겸용 버튼이 Pause 로, 멈춘 뒤 미스캔(pending) 행이 남으면
Rescan 으로 바뀐다(같은 자리에서 상태 전환). 분석/게인/파일 액션 진행 중에는
같은 버튼이 Cancel 이다(작업 성격상 이어가기 개념이 없어 Rescan 없음).

우클릭 팝업(MVP 범위): Clear Analysis(표시 리셋·파일 미변경) / Undo Gain
Changes(파일 변경) / Remove Tags(파일 변경) / Play MP3 file(기본앱 재생).
우클릭한 행이 선택에 없으면 그 행만 선택한 뒤 메뉴를 띄운다(데스크톱 관례 +
"선택 한정" 취지).

취소·진행률: 취소는 청크 경계에서 반영된다(워커가 decode 계층에 취소 콜백을
넘겨 진행 중 ffmpeg 를 즉시 kill). 긴 곡 디코딩 중 파일 내부 진행률(0~1)을
받아 상태바·진행바 세분 합산에 반영한다. undo·태그 제거는 디코딩이 없어 파일
내부 진행률이 없고 취소는 파일 경계다.

진행바 세분 합산: 분석/적용 진행바는 파일 단위가 아니라 파일 내부 진행까지
합산해 부드럽게 흐른다. 정수 진행바에 소수 진행을 싣기 위해 _PROGRESS_SCALE
(=1000)을 곱한 스케일을 쓴다: 값 = (완료 파일수 + 현재 파일 fraction) * 1000.
태그 스캔·파일 액션 진행바는 성격이 달라(내부 진행 없음) 파일 단위 방식이다.

Path\File 컬럼은 PathElideDelegate 로 그린다: 경로를 먼저 접고(C:\...\MUSIC\)
파일명을 최후까지 보존하며, 그래도 좁으면 그때만 파일명을 elide 한다.

컬럼폭·정렬·창 기하 영속화(QSettings("GaindB","GaindB")): 창을 닫을 때 저장하고
시작 시 복원한다. 저장 매체(QSettings)·키 문자열은 우리 독립 결정이고, "재기동
시 폭·창 크기·정렬 복원" 동작만 재현한다. 로그 설정(logs/*)·트레이 설정
(tray/*)·언어(i18n/*)도 같은 QSettings 에 함께 영속화한다.
컬럼 폭은 전 컬럼 Interactive(사용자 드래그로 개별 조절, 창 밖으로 넘치면
가로 스크롤 — 창 크기와 독립)로 두고, "Reset Column Widths" 는 columns.py 의
default_width 로 되돌린다. 정렬 상태 저장은 확장 기능이다.

선택 하이라이트 이어짐(완전 매끈): 스타일시트로 셀 테두리를 없애고, 선택 시 행
전체에 테마의 선택색을 균일하게 깔아 컬럼 경계에서 선택색이 갈라지지 않게 한다
(FullRowSelect 동작에 부합).

GUI 무계산 원칙: 수치는 gaindb.api 가 계산한 것만 표시한다.
정렬 순서는 프록시(뷰) 좌표, 실제 데이터는 원본 모델 좌표이므로
삭제·더블클릭·워커 결과 반영 시 반드시 좌표를 구분한다.

워커 규칙: 무거운 작업(ffmpeg 디코딩·파일 적용)은 워커에서 돌리고, 워커는
시그널만 방출한다. 모델 변경은 전부 메인 스레드의 슬롯에서 수행한다.
"""

from __future__ import annotations

import html
import os
import re
import subprocess
import sys

from PySide6.QtCore import (
    Qt, QSortFilterProxyModel, QCollator, QModelIndex, Signal, QRect, QPoint,
    QSettings, QByteArray, QEvent, QStandardPaths, QItemSelection, QItemSelectionModel,
)
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QDoubleSpinBox,
    QTableView, QToolBar, QProgressBar, QPushButton, QFileDialog,
    QAbstractItemView, QHeaderView, QRubberBand, QStyledItemDelegate, QMenu,
    QSystemTrayIcon, QStyle, QApplication, QMessageBox, QDialog,
)

from PySide6.QtGui import QAction, QActionGroup, QColor, QKeySequence, QPainter

from gui import theme
from gui.model import FileTableModel, SORT_ROLE
from gui.columns import Col, COLUMNS, COLUMN_COUNT
from gui.workers import (
    TagScanWorker, AnalyzeWorker, ApplyWorker, FileActionWorker,
    AlbumAnalyzeWorker, AlbumApplyWorker,
)
from gui.logging import (
    LogConfig, LogWriteError,
    log_error, log_analysis_track, log_analysis_album, log_change,
)
from gui.dialogs.logs_dialog import LogsDialog
from gui.dialogs.about_dialog import AboutDialog
from gui.dialogs.constant_gain_dialog import ConstantGainDialog
from gui.dialogs.help_window import HelpWindow
from gui.resources import app_icon
from gui.i18n import LANGUAGES, resolve_language, save_language, saved_language, install_translator
from gaindb.api import (
    DEFAULT_TARGET_DB, recompute_target, shift_after_apply, group_by_album,
)
from gaindb.apply_gain import track_no_clip_steps
from gaindb.decode import DecodeError, find_ffmpeg

# 진행바 세분 합산 스케일. 정수 진행바에 소수 진행(파일 내부 fraction)을 싣기
# 위한 배율. 1000 이면 0.1% 단위(소수점 한 자리)까지 표현된다.
_PROGRESS_SCALE = 1000

# 파일을 바꾸는 워커 종류(창을 닫아도 강제 종료하지 않는다).
_FILE_WRITING_KINDS = ("apply", "album_apply", "action")

# 이 값이 저장값과 다르면 이전 창 크기·컬럼 폭을 한 번 무시한다(1.0 기본 배치, D069).
_LAYOUT_VERSION = 2  # 1.4: 두 줄 머리글·좁은 폭을 기존 사용자도 한 번 보게 저장 폭 초기화(D115)

# QSettings 조직/앱 이름(크로스플랫폼: Win=레지스트리, macOS=plist).
_SETTINGS_ORG = "GaindB"
_SETTINGS_APP = "GaindB"

# ffmpeg 를 못 찾았을 때 대화상자가 가리키는 README 설치 안내 절(언어별).
_FFMPEG_HELP_URL = {
    "ko": "https://github.com/metapbl/GainDB/blob/main/README.ko.md#ffmpeg-설치",
    "en": "https://github.com/metapbl/GainDB/blob/main/README.md#installing-ffmpeg",
    "zh_CN": "https://github.com/metapbl/GainDB/blob/main/README.zh-CN.md#安装-ffmpeg",
    "ja": "https://github.com/metapbl/GainDB/blob/main/README.ja.md#ffmpeg-のインストール",
    "es": "https://github.com/metapbl/GainDB/blob/main/README.es.md#instalar-ffmpeg",
    "ru": "https://github.com/metapbl/GainDB/blob/main/README.ru.md#установка-ffmpeg",
}

# 리스트뷰 스타일시트: 표 테두리와 셀 테두리를 없애 선택 하이라이트가 컬럼 경계에서
# 갈라지지 않고 행 전체로 이어지게 한다(완전 매끈). 색은 공통 테마가 정한다.
_TABLE_QSS = """
QTableView {
    border: none;
    outline: none;
}
QTableView::item {
    border: 0px;
    padding: 0px 2px;
}
"""

def _fill(template: str, *args) -> str:
    """번역된 문장의 %1, %2 ... 를 값으로 바꾼다(한 번에 바꿔 값 안의 %를 건드리지 않음)."""
    return re.sub(r"%(\d)", lambda m: str(args[int(m.group(1)) - 1]), template)


def _default_log_path(kind: str) -> str:
    """로그 기본 경로: 문서\\Gain dB\\GainDB-<kind>.log (파일은 첫 기록 때 만든다)."""
    docs = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DocumentsLocation)
    return os.path.join(docs, "Gain dB", f"GainDB-{kind}.log")


def collect_mp3_paths(paths, recurse: bool = True) -> list[str]:
    """파일/폴더 경로 목록에서 .mp3 파일 경로를 모아 돌려준다.

    - 파일이면 확장자가 .mp3 일 때만 포함.
    - 폴더면 그 안의 .mp3 를 모으고, recurse 면 하위 폴더까지 훑는다
      (하위 폴더 포함 기본 켜짐 동작).
    반환은 절대경로, 발견 순서 유지. 중복 제거는 모델(add_paths)이 담당.
    """
    result: list[str] = []
    for p in paths:
        p = os.path.abspath(p)
        if os.path.isfile(p):
            if p.lower().endswith(".mp3"):
                result.append(p)
        elif os.path.isdir(p):
            if recurse:
                for root, _dirs, files in os.walk(p):
                    for name in sorted(files):
                        if name.lower().endswith(".mp3"):
                            result.append(os.path.join(root, name))
            else:
                for name in sorted(os.listdir(p)):
                    fp = os.path.join(p, name)
                    if os.path.isfile(fp) and name.lower().endswith(".mp3"):
                        result.append(fp)
    return result


def open_with_default_app(path: str) -> None:
    """OS 기본 앱으로 파일을 연다(더블클릭·팝업 Play 의 파일 열기 동작).

    플랫폼별 분기: Windows=os.startfile, macOS=open, Linux=xdg-open.
    실패해도 예외를 올리지 않고 호출자가 상태바로 안내하도록 예외를 전파한다.
    """
    if sys.platform.startswith("win"):
        os.startfile(path)  # type: ignore[attr-defined]  # Windows 전용
    elif sys.platform == "darwin":
        subprocess.run(["open", path], check=False)
    else:
        subprocess.run(["xdg-open", path], check=False)


def register_macos_help_menu(title: str) -> bool:
    """메뉴 막대에서 title 메뉴를 찾아 macOS 에 도움말 메뉴로 알린다(D137). 찾으면 True.

    알리지 않으면 시스템 단축키 Shift+Cmd+/ (도움말 메뉴 보기)가 이 메뉴를 펼치지 못한다.
    Qt 에는 이 기능이 없어 Objective-C 런타임을 직접 부른다. macOS 전용.
    """
    import ctypes
    from ctypes import c_char_p, c_long, c_void_p
    objc = ctypes.CDLL("/usr/lib/libobjc.dylib")
    objc.objc_getClass.restype = c_void_p
    objc.objc_getClass.argtypes = [c_char_p]
    objc.sel_registerName.restype = c_void_p
    objc.sel_registerName.argtypes = [c_char_p]

    def send(obj, selector, *args, restype=c_void_p, argtypes=()):
        call = ctypes.CFUNCTYPE(restype, c_void_p, c_void_p, *argtypes)(("objc_msgSend", objc))
        return call(obj, objc.sel_registerName(selector), *args)

    app = send(objc.objc_getClass(b"NSApplication"), b"sharedApplication")
    bar = send(app, b"mainMenu")
    for i in range(send(bar, b"numberOfItems", restype=c_long)):
        item = send(bar, b"itemAtIndex:", i, argtypes=(c_long,))
        menu = send(item, b"submenu")
        name = send(send(menu, b"title"), b"UTF8String", restype=c_char_p)
        if name is not None and name.decode("utf-8") == title:
            send(app, b"setHelpMenu:", menu, restype=None, argtypes=(c_void_p,))
            return True
    return False


class PathElideDelegate(QStyledItemDelegate):
    r"""Path\File 컬럼 전용 델리게이트: 경로를 먼저 접고 파일명을 최후까지 보존.

    표준 elide 모드는 문자열을 한 지점에서만 접어 "경로만 접고 파일명은 보존,
    그래도 좁으면 파일명 자름"이라는 2단계 규칙을 표현할 수 없다. 그래서 직접
    그린다. 셀 폭에 맞춰 단계적으로 축소한다:
      1) 전체 경로가 다 들어가면 그대로.
      2) 안 들어가면 경로를 접는다: 드라이브 + \...\ + 마지막 폴더 + \ + 파일명.
      3) 그렇게 최소로 접어도 넘치면 그때만 파일명을 뒤에서 elide 한다.
    배경·선택 하이라이트는 기본 스타일(drawControl)에 맡겨 스타일시트가 지정한
    선택색·매끈한 경계를 그대로 따른다. 전체 경로 툴팁·정렬은 모델이 담당한다.
    """

    _SEP = "\u2026"  # '...' (한 글자 말줄임표)

    def _elide_path(self, text: str, avail: int, fm) -> str:
        """text(전체 경로)를 폭 avail(px)에 맞춰 단계적으로 축소한 문자열."""
        if fm.horizontalAdvance(text) <= avail:
            return text

        sep = "\\" if "\\" in text else "/"
        parts = text.split(sep)
        if len(parts) >= 3:
            drive = parts[0]
            filename = parts[-1]
            last_dir = parts[-2]
            folded = f"{drive}{sep}{self._SEP}{sep}{last_dir}{sep}{filename}"
            if fm.horizontalAdvance(folded) <= avail:
                return folded
            prefix = f"{drive}{sep}{self._SEP}{sep}{last_dir}{sep}"
            prefix_w = fm.horizontalAdvance(prefix)
            remain = avail - prefix_w
            if remain <= 0:
                return fm.elidedText(text, Qt.TextElideMode.ElideLeft, avail)
            elided_name = fm.elidedText(
                filename, Qt.TextElideMode.ElideRight, remain)
            return prefix + elided_name

        return fm.elidedText(text, Qt.TextElideMode.ElideLeft, avail)

    def paint(self, painter, option, index):
        text = index.data(Qt.ItemDataRole.DisplayRole) or ""

        opt = self.initStyleOption_copy(option, index)
        opt.text = ""
        style = opt.widget.style() if opt.widget else QApplication.style()
        style.drawControl(QStyle.ControlElement.CE_ItemViewItem, opt, painter,
                          opt.widget)

        text_rect = style.subElementRect(
            QStyle.SubElement.SE_ItemViewItemText, opt, opt.widget)
        fm = opt.fontMetrics
        avail = text_rect.width() - 4
        shown = self._elide_path(str(text), max(avail, 0), fm)

        painter.save()
        # 실패 행은 모델이 준 경고색을 쓴다(직접 그리므로 뷰가 대신 칠해 주지 않는다).
        painter.setPen(index.data(Qt.ItemDataRole.ForegroundRole)
                       or QColor(theme.color("text")))
        painter.drawText(
            text_rect.adjusted(2, 0, -2, 0),
            int(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft),
            shown,
        )
        painter.restore()

    def initStyleOption_copy(self, option, index):
        """option 을 복사·초기화해 반환(원래 option 을 변형하지 않기 위해)."""
        from PySide6.QtWidgets import QStyleOptionViewItem
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        return opt


class FileTableView(QTableView):
    """Delete 키 삭제 + 빈 영역 고무줄 선택 + 우클릭 팝업을 지원하는 QTableView."""

    delete_requested = Signal()
    context_menu_requested = Signal(QPoint)  # 전역 좌표

    def __init__(self, parent=None):
        super().__init__(parent)
        self._rubber_band: QRubberBand | None = None
        self._rubber_origin = QPoint()
        self._rubber_active = False
        self._rubber_additive = False
        theme.notifier.changed.connect(self._repaint_viewport)

    def _repaint_viewport(self):
        self.viewport().update()

    def paintEvent(self, event):
        super().paintEvent(event)
        # 빈 목록에는 끌어다 놓기 안내를 그린다.
        model = self.model()
        if model is not None and model.rowCount() == 0:
            painter = QPainter(self.viewport())
            painter.setPen(QColor(theme.color("muted")))  # faint 는 비활성 글자 전용 (D125)
            painter.drawText(self.viewport().rect(), Qt.AlignmentFlag.AlignCenter,
                             self.tr("Drag MP3 files or folders here"))

    def keyPressEvent(self, event):
        # macOS 의 delete 키는 Backspace 로 들어온다.
        if event.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
            self.delete_requested.emit()
            event.accept()
            return
        if event.key() == Qt.Key.Key_Escape:
            if self.selectionModel() and self.selectionModel().hasSelection():
                self.clearSelection()
                event.accept()
                return
        super().keyPressEvent(event)

    def contextMenuEvent(self, event):
        """우클릭: 그 행이 선택에 없으면 그 행만 선택한 뒤 메뉴 요청을 방출."""
        pos = event.pos()
        index = self.indexAt(pos)
        if index.isValid():
            sel = self.selectionModel()
            if not sel.isRowSelected(index.row(), QModelIndex()):
                self.selectRow(index.row())
        else:
            self.clearSelection()
        self.context_menu_requested.emit(event.globalPos())
        event.accept()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            index = self.indexAt(event.position().toPoint())
            if not index.isValid():
                self._rubber_active = True
                self._rubber_origin = event.position().toPoint()
                self._rubber_additive = bool(
                    event.modifiers() & Qt.KeyboardModifier.ControlModifier
                )
                if self._rubber_band is None:
                    self._rubber_band = QRubberBand(
                        QRubberBand.Shape.Rectangle, self.viewport()
                    )
                self._rubber_band.setGeometry(
                    QRect(self._rubber_origin, self._rubber_origin))
                self._rubber_band.show()
                if not self._rubber_additive:
                    self.clearSelection()
                event.accept()
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._rubber_active and self._rubber_band is not None:
            pos = event.position().toPoint()
            rect = QRect(self._rubber_origin, pos).normalized()
            self._rubber_band.setGeometry(rect)
            self._select_in_rect(rect)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._rubber_active and event.button() == Qt.MouseButton.LeftButton:
            self._rubber_active = False
            if self._rubber_band is not None:
                self._rubber_band.hide()
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def _select_in_rect(self, rect: QRect):
        """뷰포트 좌표 사각형 rect 에 걸치는 행을 선택한다."""
        sel_model = self.selectionModel()
        model = self.model()
        if model is None:
            return

        from PySide6.QtCore import QItemSelection, QItemSelectionModel

        selection = QItemSelection()
        last_col = model.columnCount() - 1
        for r in range(model.rowCount()):
            row_rect = self.visualRect(model.index(r, 0))
            if row_rect.top() <= rect.bottom() and row_rect.bottom() >= rect.top():
                left = model.index(r, 0)
                right = model.index(r, last_col)
                selection.select(left, right)

        if self._rubber_additive:
            sel_model.select(
                selection,
                QItemSelectionModel.SelectionFlag.Select
                | QItemSelectionModel.SelectionFlag.Rows,
            )
        else:
            sel_model.select(
                selection,
                QItemSelectionModel.SelectionFlag.ClearAndSelect
                | QItemSelectionModel.SelectionFlag.Rows,
            )


class NaturalSortProxy(QSortFilterProxyModel):
    """Windows 11 탐색기식 자연 정렬 프록시."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSortRole(SORT_ROLE)
        self._collator = QCollator()
        self._collator.setNumericMode(True)
        self._collator.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)

    def lessThan(self, left: QModelIndex, right: QModelIndex) -> bool:
        lv = self.sourceModel().data(left, SORT_ROLE)
        rv = self.sourceModel().data(right, SORT_ROLE)

        if lv is None and rv is None:
            return False
        descending = self.sortOrder() == Qt.SortOrder.DescendingOrder
        if lv is None:
            return descending
        if rv is None:
            return not descending

        if isinstance(lv, str) or isinstance(rv, str):
            return self._collator.compare(str(lv), str(rv)) < 0
        return lv < rv


class MainWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Gain dB")
        self.resize(1040, 560)
        self.setAcceptDrops(True)

        self._settings = QSettings(_SETTINGS_ORG, _SETTINGS_APP)
        self._log_config = LogConfig()
        self._load_log_config()
        # 현재 언어(gui.i18n.resolve_language 로 결정. 진입점에서 이미 translator
        # 를 설치했으므로 여기선 메뉴 체크 표시·재선택 판정에만 쓴다).
        self._current_language = resolve_language()
        # 트레이: 지연 생성(트레이 아이콘은 최소화 시 처음 필요). _tray 는
        # QSystemTrayIcon 또는 None. _minimize_to_tray 는 옵션 상태(기본 꺼짐).
        self._tray: QSystemTrayIcon | None = None
        self._minimize_to_tray = False
        self._load_tray_config()

        self.model = FileTableModel(self)
        self.proxy = NaturalSortProxy(self)
        self.proxy.setSourceModel(self.model)

        # 실행 중 워커 보유(GC 방지). 한 번에 한 종류만 돈다(busy 잠금).
        # _worker_kind: "scan"|"analyze"|"apply"|"action"|
        #               "album_analyze"|"album_apply"|None.
        self._worker = None
        self._worker_kind: str | None = None
        self._scanned_count = 0
        self._scan_offset = 0
        self._scan_total = 0
        self._analyzed_count = 0
        self._applied_count = 0
        self._failed_count = 0
        self._batch_total = 0
        self._action_done = 0
        self._action_verb = ""
        self._action_kind = ""
        self._current_name = ""
        self._current_fraction = 0.0
        # 진행바 전용 base(완료 곡 수). file_progress 와 progress 가
        # 같은 base 를 공유해 진행바 튐을 막는다(_analyzed_count 는
        # 성공만 세어 base 로 못 씀 - 실패 곡이 섞이면 엇갈리기 때문).
        self._progress_base = 0
        self._album_applying = False

        # Album 씨앗: {path: analyze_album_file 원재료(histogram 포함)}.
        # Album Analysis 로 채우고 Album Gain 이 재사용해 이중 디코딩을 막는다.
        # 파일 목록 변경 시 통째로 비운다(_invalidate_album_seeds).
        self._album_raws: dict[str, dict] = {}

        self._build_menubar()
        self._build_toolbar()
        self._build_language_menu()
        self._build_central()
        self._build_statusbar()
        self._build_context_menu()
        self._build_tray()
        self._apply_maximizing()  # 창 기본 폭 계산 전에 숨김 컬럼을 정한다
        self._restore_settings()
        self._update_action_states()
        self.table.setFocus()  # 시작부터 Ctrl+A·Ctrl+V 가 목표 볼륨 칸이 아니라 파일 선택으로(D117)

    # --- UI 구성 ---

    def _build_menubar(self):
        """메뉴바를 구성한다. Track 액션은 QAction 을 툴바와 공유.

        Track 액션(act_*)은 _build_toolbar 에서 만든다. 메뉴바를 먼저 만들되
        Track 액션은 _build_toolbar 뒤 _wire_menu_actions 에서 addAction 한다.
        여기서는 메뉴와 Album 신규 액션만 만든다(단축키·enabled 통일).
        """
        mb = self.menuBar()
        self.menu_file = mb.addMenu(self.tr("File"))
        self.menu_analysis = mb.addMenu(self.tr("Analysis"))
        self.menu_modify = mb.addMenu(self.tr("Modify"))
        self.menu_options = mb.addMenu(self.tr("Options"))
        # Language 메뉴는 _build_language_menu 에서 마지막에 추가(오른쪽 끝).

        # Album 신규 액션(Track act_* 는 툴바에서 생성 후 공유).
        self.act_album_analyze = QAction(self.tr("Album Analysis"), self)
        self.act_album_analyze.setShortcut(QKeySequence("Ctrl+U"))
        self._set_shortcut_tip(self.act_album_analyze, self.tr("Analyze album gain per folder/group without applying"))
        self.act_album_analyze.triggered.connect(self._on_album_analyze)

        # Max No-clip analysis(원본: Maximizing 기능을 켰을 때만 보임, D101·D102).
        self.act_max_amp_analysis = QAction(self.tr("Max No-clip analysis"), self)
        self.act_max_amp_analysis.setShortcut(QKeySequence("Ctrl+M"))
        self._set_shortcut_tip(self.act_max_amp_analysis, self.tr(
            "Find only the max amplitude of files, without loudness analysis"))
        self.act_max_amp_analysis.triggered.connect(self._on_max_amp_analysis)

        self.act_album_gain = QAction(self.tr("Album Gain"), self)
        self.act_album_gain.setShortcut(QKeySequence("Ctrl+B"))
        self._set_shortcut_tip(self.act_album_gain, self.tr("Apply album gain to files per folder/group"))
        self.act_album_gain.triggered.connect(self._on_album_gain)

        # 선택 메뉴(원본 GUI 파일 메뉴, D113).
        self.act_select_all = QAction(self.tr("Select All Files"), self)
        self.act_select_all.setShortcut(QKeySequence("Ctrl+A"))
        self.act_select_all.triggered.connect(lambda: self.table.selectAll())
        self.act_select_none = QAction(self.tr("Select No Files"), self)
        self.act_select_none.setShortcut(QKeySequence("Ctrl+N"))
        self.act_select_none.triggered.connect(lambda: self.table.clearSelection())
        self.act_invert_selection = QAction(self.tr("Invert selection"), self)
        self.act_invert_selection.setShortcut(QKeySequence("Ctrl+V"))
        self.act_invert_selection.triggered.connect(self._invert_selection)

        # Apply Constant Gain(원본 GUI Modify Gain 메뉴, D103).
        self.act_constant_gain = QAction(self.tr("Apply Constant Gain..."), self)
        self.act_constant_gain.setShortcut(QKeySequence("Ctrl+O"))
        self._set_shortcut_tip(self.act_constant_gain, self.tr(
            "Apply the same gain change to files without analysis"))
        self.act_constant_gain.triggered.connect(self._on_constant_gain)

        # Max No-clip 적용(원본: Maximizing 기능을 켰을 때만 보임, D102).
        self.act_max_noclip_each = QAction(self.tr("Apply Max No-clip Gain for Each file"), self)
        self.act_max_noclip_each.setShortcut(QKeySequence("Ctrl+X"))
        self._set_shortcut_tip(self.act_max_noclip_each, self.tr(
            "Raise each file to the highest gain that does not clip"))
        self.act_max_noclip_each.triggered.connect(lambda: self._on_max_noclip(False))
        self.act_max_noclip_album = QAction(self.tr("Apply Max No-clip Gain for Album"), self)
        self.act_max_noclip_album.setShortcut(QKeySequence("Ctrl+L"))
        self._set_shortcut_tip(self.act_max_noclip_album, self.tr(
            "Raise each album by the highest gain that does not clip any of its files"))
        self.act_max_noclip_album.triggered.connect(lambda: self._on_max_noclip(True))

        # Clear Analysis(선택 행 표시 리셋) — 팝업 핸들러 재사용.
        self.act_clear_analysis = QAction(self.tr("Clear Analysis"), self)
        self.act_clear_analysis.setToolTip(self.tr(
            "Clear analysis values of selected files (does not change files)"))
        self.act_clear_analysis.triggered.connect(self._on_ctx_clear_analysis)

        # Undo(선택 행 게인 되돌리기) — 팝업 핸들러 재사용.
        self.act_undo = QAction(self.tr("Undo Gain Changes"), self)
        self.act_undo.setToolTip(self.tr("Undo gain changes of selected files"))
        self.act_undo.triggered.connect(self._on_ctx_undo)

        # Each folder is album — 체크 액션, 기본 켜짐.
        self.act_each_folder_album = QAction(self.tr("Each folder is album"), self)
        self.act_each_folder_album.setCheckable(True)
        self.act_each_folder_album.setChecked(True)
        self.act_each_folder_album.setToolTip(self.tr(
            "Treat each folder as a separate album (else all files = one album)"))

        # Minimize to tray — 체크 액션, 기본 꺼짐.
        self.act_minimize_to_tray = QAction(self.tr("Minimize to tray"), self)
        self.act_minimize_to_tray.setCheckable(True)
        self.act_minimize_to_tray.setChecked(self._minimize_to_tray)
        self.act_minimize_to_tray.setToolTip(self.tr(
            "When minimized, hide the window and show a system tray icon"))
        self.act_minimize_to_tray.toggled.connect(self._on_toggle_tray_option)

        # 원본 mp3gain GUI 의 옵션(F8). 체크 상태는 설정에 저장, 기본 꺼짐.
        self.act_preserve_time = self._add_option_action(
            "options/preserve_time", self.tr("Preserve file date/time"),
            self.tr("Keep each file's modified time when changing gain or tags"))
        self.act_track_no_clip = self._add_option_action(
            "options/track_no_clip", self.tr("Don't clip when doing Track Gain"),
            self.tr("Lower Track Gain so that no clipping occurs"))
        self.act_recalc_tags = self._add_option_action(
            "options/recalc_tags", self.tr("Re-calculate (do not read tags)"),
            self.tr("Do not read stored values when adding files; Track Gain analyzes them"))
        self.act_maximizing = self._add_option_action(
            "options/maximizing", self.tr("Enable \"Maximizing\" features"),
            self.tr("Show Max No-clip analysis and the Max Noclip Gain column"))
        self.act_maximizing.toggled.connect(self._on_toggle_maximizing)

        # Theme — 시스템 따라가기/다크/라이트 상호배타 선택(즉시 전환·저장).
        self.menu_theme = QMenu(self.tr("Theme"), self)
        self.act_contrast_note = QAction(
            self.tr("High contrast is on. Change it in system settings."), self)
        self.act_contrast_note.setEnabled(False)
        self.menu_theme.addAction(self.act_contrast_note)
        self._contrast_sep = self.menu_theme.addSeparator()
        self._theme_group = QActionGroup(self)
        self._theme_group.setExclusive(True)
        saved_mode = self._settings.value("ui/theme_mode", "system", type=str)
        self.act_theme_system = self._add_theme_action(
            self.tr("System"), "system", saved_mode)
        self.act_theme_dark = self._add_theme_action(
            self.tr("Dark"), "dark", saved_mode)
        self.act_theme_light = self._add_theme_action(
            self.tr("Light"), "light", saved_mode)
        self._theme_group.triggered.connect(self._on_theme_selected)
        theme.notifier.changed.connect(self._sync_theme_choice)
        self._sync_theme_choice()

        # Logs... — 로그 설정 다이얼로그 열기.
        self.act_logs = QAction(self.tr("Logs..."), self)
        self.act_logs.setToolTip(self.tr(
            "Configure error / analysis / change log files"))
        self.act_logs.triggered.connect(self._on_open_logs)

        # Reset Column Widths — 기본폭으로 되돌림.
        self.act_reset_columns = QAction(self.tr("Reset Column Widths"), self)
        self.act_reset_columns.setToolTip(self.tr(
            "Reset all column widths to their defaults"))
        self.act_reset_columns.triggered.connect(self._reset_column_widths)

        # 도움말 창(F12). 작업 중에도 열 수 있게 _update_action_states 에서 끄지 않는다.
        self._help_window = None
        self.act_help = QAction(self.tr("%1 Help").replace("%1", "Gain dB"), self)
        self.act_help.setShortcut(QKeySequence("F1"))
        self.act_help.triggered.connect(self._on_help)

        # About — 프로그램 정보·라이선스·서드파티 고지 다이얼로그.
        self.act_about = QAction(
            self.tr("About %1").replace("%1", "Gain dB"), self)
        self.act_about.setToolTip(self.tr(
            "Show program information and license notices"))
        self.act_about.triggered.connect(self._on_about)

    def _set_shortcut_tip(self, action: QAction, text: str) -> None:
        """툴팁 끝에 단축키를 OS 표기(macOS 는 ⌘)로 붙인다."""
        shortcut = action.shortcut().toString(QKeySequence.SequenceFormat.NativeText)
        action.setToolTip(f"{text} ({shortcut})")

    def _add_option_action(self, key: str, text: str, tip: str) -> QAction:
        """설정 key 에 체크 상태를 저장하는 옵션 액션(기본 꺼짐)."""
        action = QAction(text, self)
        action.setToolTip(tip)
        action.setCheckable(True)
        action.setChecked(self._settings.value(key, False, type=bool))
        action.toggled.connect(lambda on: self._settings.setValue(key, on))
        return action

    def _add_theme_action(self, text: str, mode: str, saved_mode: str) -> QAction:
        action = QAction(text, self)
        action.setCheckable(True)
        action.setData(mode)
        action.setChecked(mode == saved_mode)
        self._theme_group.addAction(action)
        self.menu_theme.addAction(action)
        return action

    def _sync_theme_choice(self):
        """고대비면 OS 가 색을 정하므로 다크·라이트 선택을 끄고 이유를 보인다 (D124)."""
        contrast = theme.high_contrast()
        self._theme_group.setEnabled(not contrast)
        self.act_contrast_note.setVisible(contrast)
        self._contrast_sep.setVisible(contrast)

    def _on_theme_selected(self, action: QAction):
        """Theme 메뉴 선택: 저장하고 즉시 전환한다."""
        mode = action.data()
        self._settings.setValue("ui/theme_mode", mode)
        theme.apply_theme(QApplication.instance(), mode)

    def _wire_menu_actions(self):
        """툴바 Track 액션이 만들어진 뒤 메뉴에 배치한다(액션 공유)."""
        self.menu_file.addAction(self.act_add_files)
        self.menu_file.addAction(self.act_add_folder)
        self.menu_file.addSeparator()
        self.menu_file.addAction(self.act_select_all)
        self.menu_file.addAction(self.act_select_none)
        self.menu_file.addAction(self.act_invert_selection)
        self.menu_file.addSeparator()
        self.menu_file.addAction(self.act_clear)

        self.menu_analysis.addAction(self.act_analyze)
        self.menu_analysis.addAction(self.act_album_analyze)
        self.menu_analysis.addAction(self.act_max_amp_analysis)
        self.menu_analysis.addSeparator()
        self.menu_analysis.addAction(self.act_clear_analysis)

        self.menu_modify.addAction(self.act_gain)
        self.menu_modify.addAction(self.act_album_gain)
        self.menu_modify.addAction(self.act_constant_gain)
        self.menu_modify.addAction(self.act_max_noclip_each)
        self.menu_modify.addAction(self.act_max_noclip_album)
        self.menu_modify.addSeparator()
        self.menu_modify.addAction(self.act_undo)

        self.menu_options.addAction(self.act_each_folder_album)
        self.menu_options.addAction(self.act_minimize_to_tray)
        self.menu_options.addAction(self.act_preserve_time)
        self.menu_options.addAction(self.act_track_no_clip)
        self.menu_options.addAction(self.act_recalc_tags)
        self.menu_options.addAction(self.act_maximizing)
        self.menu_options.addSeparator()
        self.menu_options.addMenu(self.menu_theme)
        self.menu_options.addAction(self.act_logs)
        self.menu_options.addAction(self.act_reset_columns)

    def _build_language_menu(self):
        """Language 메뉴를 구성하고, 그 뒤에 Help 메뉴를 맨 오른쪽에 둔다.

        지원 언어(자기 이름 표기)를 QActionGroup 으로 상호배타 체크한다. 현재 언어에 체크를
        표시하고, 다른 언어를 고르면 _on_language_selected 가 저장+즉시 전환한다.
        언어 표기 자체는 각 언어의 자기 이름(English / 한국어)이라 tr() 대상이
        아니다(어느 언어로 보든 자기 이름은 동일하게 보이는 게 관례).
        Help 메뉴는 관례상 맨 오른쪽이므로 Language 다음에 추가한다.
        """
        mb = self.menuBar()
        self.menu_language = mb.addMenu(self.tr("Language"))

        self._lang_group = QActionGroup(self)
        self._lang_group.setExclusive(True)

        # 맨 위 System default: 고른 언어가 없으면 체크(D114). data "" = 저장값 지우기.
        saved = saved_language()
        self.act_lang_system = QAction(self.tr("System default"), self)
        self.act_lang_system.setCheckable(True)
        self.act_lang_system.setData("")
        self.act_lang_system.setChecked(not saved)
        self._lang_group.addAction(self.act_lang_system)
        self.menu_language.addAction(self.act_lang_system)
        self.menu_language.addSeparator()

        for code, name in LANGUAGES.items():
            act = QAction(name, self)
            act.setCheckable(True)
            act.setData(code)
            act.setChecked(code == saved)  # 고른 언어에 체크 표시
            self._lang_group.addAction(act)
            self.menu_language.addAction(act)

        self._lang_group.triggered.connect(self._on_language_selected)

        # Help 메뉴(맨 오른쪽): 액션은 _build_menubar 에서 생성됨.
        self.menu_help = mb.addMenu(self.tr("Help"))
        self.menu_help.addAction(self.act_help)
        self.menu_help.addSeparator()
        self.menu_help.addAction(self.act_about)

        # 액션에 이미 있는 설명을 메뉴에서도 보인다(D130).
        for menu in (self.menu_file, self.menu_analysis, self.menu_modify,
                     self.menu_options, self.menu_help):
            menu.setToolTipsVisible(True)

    def _on_language_selected(self, action: QAction):
        """언어 메뉴 선택: 저장(System default 면 지움) 후, 언어가 바뀌면 즉시 전환."""
        save_language(action.data())
        lang = resolve_language()
        if lang == self._current_language:
            return
        self._current_language = lang
        app = QApplication.instance()
        if app is not None:
            install_translator(app, lang)
        # install_translator 성공 시 Qt 가 LanguageChange 이벤트를 흘려
        # changeEvent -> _retranslate_ui 가 호출된다. 만약 이벤트가 안 오면
        # (드묾) 명시적으로 한 번 더 부른다(안전망).
        self._retranslate_ui()

    def _retranslate_ui(self):
        """정적 UI 문자열을 현재 언어로 다시 세팅한다(즉시 전환 시 호출).

        메뉴 제목·액션 캡션/툴팁·툴바·트레이 메뉴·target 라벨·컨텍스트 메뉴·
        진행 버튼 기본 텍스트를 다시 tr() 한다. 컬럼 헤더는 model.headerData 가
        tr() 하므로 헤더만 갱신 신호를 보낸다. 동적 상태바 문구는 다음 갱신 때
        새 언어로 나오므로 여기선 마지막 정적 메시지만 다시 세팅한다.
        """
        # 메뉴 제목.
        self.menu_file.setTitle(self.tr("File"))
        self.menu_analysis.setTitle(self.tr("Analysis"))
        self.menu_modify.setTitle(self.tr("Modify"))
        self.menu_options.setTitle(self.tr("Options"))
        self.menu_help.setTitle(self.tr("Help"))
        self.menu_language.setTitle(self.tr("Language"))
        self.act_lang_system.setText(self.tr("System default"))

        # Track 액션.
        self.act_add_files.setText(self.tr("Add Files"))
        self._set_shortcut_tip(self.act_add_files, self.tr("Add MP3 files to the list"))
        self.act_add_folder.setText(self.tr("Add Folder"))
        self._set_shortcut_tip(self.act_add_folder, self.tr("Add all MP3 files in a folder"))
        self.act_analyze.setText(self.tr("Track Analysis"))
        self._set_shortcut_tip(self.act_analyze, self.tr("Analyze track gain without applying"))
        self.act_gain.setText(self.tr("Track Gain"))
        self._set_shortcut_tip(self.act_gain, self.tr("Apply track gain to files"))
        self.act_clear.setText(self.tr("Clear All"))
        self._set_shortcut_tip(self.act_clear, self.tr("Clear all files from the list"))

        # Album 액션.
        self.act_album_analyze.setText(self.tr("Album Analysis"))
        self._set_shortcut_tip(self.act_album_analyze, self.tr("Analyze album gain per folder/group without applying"))
        self.act_select_all.setText(self.tr("Select All Files"))
        self.act_select_none.setText(self.tr("Select No Files"))
        self.act_invert_selection.setText(self.tr("Invert selection"))
        self.act_album_gain.setText(self.tr("Album Gain"))
        self._set_shortcut_tip(self.act_album_gain, self.tr("Apply album gain to files per folder/group"))
        self.act_constant_gain.setText(self.tr("Apply Constant Gain..."))
        self._set_shortcut_tip(self.act_constant_gain, self.tr(
            "Apply the same gain change to files without analysis"))

        # 분석/수정/옵션 부속 액션.
        self.act_clear_analysis.setText(self.tr("Clear Analysis"))
        self.act_clear_analysis.setToolTip(self.tr(
            "Clear analysis values of selected files (does not change files)"))
        self.act_undo.setText(self.tr("Undo Gain Changes"))
        self.act_undo.setToolTip(self.tr("Undo gain changes of selected files"))
        self.act_each_folder_album.setText(self.tr("Each folder is album"))
        self.act_each_folder_album.setToolTip(self.tr(
            "Treat each folder as a separate album (else all files = one album)"))
        self.act_minimize_to_tray.setText(self.tr("Minimize to tray"))
        self.act_minimize_to_tray.setToolTip(self.tr(
            "When minimized, hide the window and show a system tray icon"))
        self.act_preserve_time.setText(self.tr("Preserve file date/time"))
        self.act_preserve_time.setToolTip(self.tr(
            "Keep each file's modified time when changing gain or tags"))
        self.act_track_no_clip.setText(self.tr("Don't clip when doing Track Gain"))
        self.act_track_no_clip.setToolTip(self.tr(
            "Lower Track Gain so that no clipping occurs"))
        self.act_recalc_tags.setText(self.tr("Re-calculate (do not read tags)"))
        self.act_recalc_tags.setToolTip(self.tr(
            "Do not read stored values when adding files; Track Gain analyzes them"))
        self.act_maximizing.setText(self.tr("Enable \"Maximizing\" features"))
        self.act_maximizing.setToolTip(self.tr(
            "Show Max No-clip analysis and the Max Noclip Gain column"))
        self.act_max_amp_analysis.setText(self.tr("Max No-clip analysis"))
        self.act_max_noclip_each.setText(self.tr("Apply Max No-clip Gain for Each file"))
        self._set_shortcut_tip(self.act_max_noclip_each, self.tr(
            "Raise each file to the highest gain that does not clip"))
        self.act_max_noclip_album.setText(self.tr("Apply Max No-clip Gain for Album"))
        self._set_shortcut_tip(self.act_max_noclip_album, self.tr(
            "Raise each album by the highest gain that does not clip any of its files"))
        self._set_shortcut_tip(self.act_max_amp_analysis, self.tr(
            "Find only the max amplitude of files, without loudness analysis"))
        self.menu_theme.setTitle(self.tr("Theme"))
        self.act_contrast_note.setText(
            self.tr("High contrast is on. Change it in system settings."))
        self.act_theme_system.setText(self.tr("System"))
        self.act_theme_dark.setText(self.tr("Dark"))
        self.act_theme_light.setText(self.tr("Light"))
        self.act_logs.setText(self.tr("Logs..."))
        self.act_logs.setToolTip(self.tr(
            "Configure error / analysis / change log files"))
        self.act_reset_columns.setText(self.tr("Reset Column Widths"))
        self.act_reset_columns.setToolTip(self.tr(
            "Reset all column widths to their defaults"))
        self.act_help.setText(self.tr("%1 Help").replace("%1", "Gain dB"))
        if self._help_window is not None:
            self._help_window.render_text(self._ffmpeg_help_url())
        self.act_about.setText(self.tr("About %1").replace("%1", "Gain dB"))
        self.act_about.setToolTip(self.tr(
            "Show program information and license notices"))

        # target 라벨/노트.
        self.lbl_target.setText(self.tr("Target Volume:"))
        self.lbl_target_note.setText(self.tr(
            "(ReplayGain 89 dB reference)"))
        self.lbl_target_note.setToolTip(self.tr(
            "This target is relative to the ReplayGain specification's 89 dB "
            "reference level. It is not an absolute SPL or LUFS level."))
        self.lbl_progress.setText(self.tr("Progress:"))

        # 컨텍스트 메뉴.
        self.ctx_clear_analysis.setText(self.tr("Clear Analysis"))
        self.ctx_undo.setText(self.tr("Undo Gain Changes"))
        self.ctx_remove_tags.setText(self.tr("Remove Tags from Files"))
        self.ctx_play.setText(self.tr("Play MP3 file"))

        # 트레이 메뉴.
        if self._tray is not None:
            self.tray_act_restore.setText(self.tr("Restore"))
            self.tray_act_exit.setText(self.tr("Exit"))
            self._tray.setToolTip("Gain dB")

        # 빈 목록 안내도 다시 그린다.
        self.table.viewport().update()

        # 컬럼 헤더는 model.headerData 가 tr() 하므로 헤더 갱신 신호만.
        self.model.headerDataChanged.emit(
            Qt.Orientation.Horizontal, 0, COLUMN_COUNT - 1)
        if self._fit_header_widths():
            self._widen_to_fit()

        # 겸용 버튼·상태바는 현재 상태 기준으로 다시 세팅(정적 부분만).
        self._update_action_states()

    def _style_toolbar(self):
        # 테마가 구분선을 그리지 않아 Qt 기본색이 다크에서 거의 안 보인다(1.07:1). @line 도 흐려 @line2(1.6:1).
        self._toolbar.setStyleSheet(theme.qss(
            "QToolBar::separator { background: @line2; width: 1px; margin: 4px 4px; }"))

    def _build_toolbar(self):
        tb = QToolBar("Main", self)
        tb.setMovable(False)
        self.addToolBar(tb)
        self._toolbar = tb
        theme.notifier.changed.connect(self._style_toolbar)
        self._style_toolbar()

        self.act_add_files = QAction(self.tr("Add Files"), self)
        self.act_add_files.setShortcut(QKeySequence("Ctrl+F"))
        self._set_shortcut_tip(self.act_add_files, self.tr("Add MP3 files to the list"))
        self.act_add_files.triggered.connect(self._on_add_files)
        tb.addAction(self.act_add_files)

        self.act_add_folder = QAction(self.tr("Add Folder"), self)
        self.act_add_folder.setShortcut(QKeySequence("Ctrl+D"))
        self._set_shortcut_tip(self.act_add_folder, self.tr("Add all MP3 files in a folder"))
        self.act_add_folder.triggered.connect(self._on_add_folder)
        tb.addAction(self.act_add_folder)

        tb.addSeparator()

        self.act_analyze = QAction(self.tr("Track Analysis"), self)
        self.act_analyze.setShortcut(QKeySequence("Ctrl+T"))
        self._set_shortcut_tip(self.act_analyze, self.tr("Analyze track gain without applying"))
        self.act_analyze.triggered.connect(self._on_analyze)
        tb.addAction(self.act_analyze)

        self.act_gain = QAction(self.tr("Track Gain"), self)
        self.act_gain.setShortcut(QKeySequence("Ctrl+G"))
        self._set_shortcut_tip(self.act_gain, self.tr("Apply track gain to files"))
        self.act_gain.triggered.connect(self._on_gain)
        tb.addAction(self.act_gain)

        tb.addSeparator()

        # Album 액션도 툴바에 노출(메뉴와 QAction 공유).
        tb.addAction(self.act_album_analyze)
        tb.addAction(self.act_album_gain)

        tb.addSeparator()

        self.act_clear = QAction(self.tr("Clear All"), self)
        # macOS 의 delete 키는 Backspace 로 들어온다.
        self.act_clear.setShortcuts([QKeySequence("Ctrl+Shift+Delete"),
                                     QKeySequence("Ctrl+Shift+Backspace")])
        self._set_shortcut_tip(self.act_clear, self.tr("Clear all files from the list"))
        self.act_clear.triggered.connect(self._on_clear)
        tb.addAction(self.act_clear)

        # 툴바 Track 액션이 준비됐으니 메뉴에 배치(액션 공유).
        self._wire_menu_actions()

    def _build_central(self):
        central = QWidget(self)
        layout = QVBoxLayout(central)

        target_row = QHBoxLayout()
        self.lbl_target = QLabel(self.tr("Target Volume:"))
        target_row.addWidget(self.lbl_target)
        self.spin_target = QDoubleSpinBox(self)
        self.spin_target.setDecimals(1)
        self.spin_target.setSingleStep(1.0)
        self.spin_target.setRange(75.0, 105.0)
        self.spin_target.setValue(DEFAULT_TARGET_DB)
        self.spin_target.setSuffix(" dB")
        self.spin_target.valueChanged.connect(self._on_target_changed)
        target_row.addWidget(self.spin_target)
        self.lbl_target_note = QLabel(self.tr(
            "(ReplayGain 89 dB reference)"))
        self.lbl_target_note.setToolTip(self.tr(
            "This target is relative to the ReplayGain specification's 89 dB "
            "reference level. It is not an absolute SPL or LUFS level."
        ))
        target_row.addWidget(self.lbl_target_note)
        target_row.addStretch(1)
        layout.addLayout(target_row)

        self.table = FileTableView(self)
        self.table.setModel(self.proxy)
        self.table.selectionModel().selectionChanged.connect(
            self._update_selection_actions)
        self.table.setSortingEnabled(True)
        self.table.setItemDelegateForColumn(
            int(Col.NAME), PathElideDelegate(self.table))
        self.table.verticalHeader().setDefaultSectionSize(22)
        self.table.sortByColumn(int(Col.NAME), Qt.SortOrder.AscendingOrder)
        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.ExtendedSelection)
        # 완전 매끈: 세로 그리드선 끔 + 스타일시트로 셀 테두리·헤더 구분선 제거.
        # 선택 하이라이트가 컬럼 경계 없이 행 전체로 이어진다.
        self.table.setShowGrid(False)
        self.table.setStyleSheet(_TABLE_QSS)
        # 교대 행 색상은 선택색과 뒤섞여 경계가 도드라져 보이므로 끈다.
        self.table.setAlternatingRowColors(False)
        self.table.verticalHeader().setVisible(False)
        self.table.delete_requested.connect(self._on_delete_selected)
        self.table.doubleClicked.connect(self._on_double_click)
        self.table.context_menu_requested.connect(self._show_context_menu)
        header = self.table.horizontalHeader()
        # 전 컬럼 Interactive(드래그한 경계가 그대로 움직이고 다른 컬럼은 유지,
        # 창 밖으로 넘치면 가로 스크롤 — 창 크기와 독립).
        # 마지막 섹션 자동 확장을 꺼야 "드래그 반대편이 움직이는" 현상이 없다.
        header.setStretchLastSection(False)
        self.model.header_advance = lambda text: header.fontMetrics().horizontalAdvance(text)
        for cdef in COLUMNS:
            header.setSectionResizeMode(
                int(cdef.index), QHeaderView.ResizeMode.Interactive)
            self.table.setColumnWidth(int(cdef.index), self._default_column_width(cdef))
        self.model.rowsInserted.connect(self._update_action_states)
        self.model.rowsRemoved.connect(self._update_action_states)
        self.model.modelReset.connect(self._update_action_states)
        layout.addWidget(self.table)

        prog_row = QHBoxLayout()
        self.lbl_progress = QLabel(self.tr("Progress:"))
        prog_row.addWidget(self.lbl_progress)
        self.progress = QProgressBar(self)
        self.progress.setValue(0)
        prog_row.addWidget(self.progress, 1)
        # 테마가 막대 안 글자를 숨기므로 퍼센트는 옆 라벨에 쓴다.
        self.lbl_percent = QLabel("0%", self)
        self.lbl_percent.setMinimumWidth(
            self.lbl_percent.fontMetrics().horizontalAdvance("100%"))
        self.lbl_percent.setAlignment(Qt.AlignmentFlag.AlignRight
                                      | Qt.AlignmentFlag.AlignVCenter)
        prog_row.addWidget(self.lbl_percent)
        self.progress.valueChanged.connect(self._update_percent)
        self.btn_action = QPushButton(self.tr("Cancel"), self)
        self.btn_action.setEnabled(False)
        self.btn_action.clicked.connect(self._on_action_button)
        prog_row.addWidget(self.btn_action)
        layout.addLayout(prog_row)

        self.setCentralWidget(central)

    def _update_percent(self, value: int) -> None:
        span = self.progress.maximum() - self.progress.minimum()
        percent = (value - self.progress.minimum()) * 100 // span if span > 0 else 0
        self.lbl_percent.setText(f"{percent}%")

    def _build_statusbar(self):
        self.statusBar().showMessage(self.tr("Ready"))

    def _build_context_menu(self):
        """우클릭 팝업(MVP 항목)을 구성한다."""
        self.ctx_menu = QMenu(self)

        self.ctx_clear_analysis = QAction(self.tr("Clear Analysis"), self)
        self.ctx_clear_analysis.triggered.connect(self._on_ctx_clear_analysis)
        self.ctx_menu.addAction(self.ctx_clear_analysis)

        self.ctx_menu.addSeparator()

        self.ctx_undo = QAction(self.tr("Undo Gain Changes"), self)
        self.ctx_undo.triggered.connect(self._on_ctx_undo)
        self.ctx_menu.addAction(self.ctx_undo)

        self.ctx_remove_tags = QAction(self.tr("Remove Tags from Files"), self)
        self.ctx_remove_tags.triggered.connect(self._on_ctx_remove_tags)
        self.ctx_menu.addAction(self.ctx_remove_tags)

        self.ctx_menu.addSeparator()

        self.ctx_play = QAction(self.tr("Play MP3 file"), self)
        self.ctx_play.triggered.connect(self._on_ctx_play)
        self.ctx_menu.addAction(self.ctx_play)

    # --- 트레이(최소화→트레이 + 팝업) ---

    def _build_tray(self):
        """시스템 트레이 아이콘과 팝업 메뉴를 구성한다(숨김 상태로 시작).

        트레이 아이콘 자체는 지금 만들어 두되, 최소화→트레이 옵션이 켜져
        실제 최소화가 일어날 때만 show() 한다. 트레이 미지원 환경(드묾)에서는
        옵션이 무효가 되도록 isSystemTrayAvailable 로 방어한다.
        """
        if not QSystemTrayIcon.isSystemTrayAvailable():
            self._tray = None
            return

        icon = app_icon()
        if icon.isNull():
            # 아이콘 파일이 없으면 표준 스타일 아이콘으로 대체(트레이가 비어
            # 보이지 않도록). 기능은 동일.
            icon = self.style().standardIcon(
                QStyle.StandardPixmap.SP_ComputerIcon)

        self._tray = QSystemTrayIcon(icon, self)
        self._tray.setToolTip("Gain dB")

        tray_menu = QMenu()
        self.tray_act_restore = QAction(self.tr("Restore"), self)
        self.tray_act_restore.triggered.connect(self._restore_from_tray)
        tray_menu.addAction(self.tray_act_restore)
        tray_menu.addSeparator()
        self.tray_act_exit = QAction(self.tr("Exit"), self)
        self.tray_act_exit.triggered.connect(self._exit_app)
        tray_menu.addAction(self.tray_act_exit)
        self._tray.setContextMenu(tray_menu)

        # 좌클릭/더블클릭 = 복원. 우클릭은 setContextMenu 가 자동 처리.
        self._tray.activated.connect(self._on_tray_activated)

    def _on_tray_activated(self, reason):
        """트레이 아이콘 클릭. 좌클릭/더블클릭이면 창을 복원한다."""
        if reason in (
            QSystemTrayIcon.ActivationReason.Trigger,
            QSystemTrayIcon.ActivationReason.DoubleClick,
        ):
            self._restore_from_tray()

    def _restore_from_tray(self):
        """트레이에서 창을 복원한다: 트레이 아이콘 숨김 + 창 표시·활성화."""
        if self._tray is not None:
            self._tray.hide()
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def _exit_app(self):
        """트레이 Exit: 창을 닫아 정리(설정 저장·워커 종료)한 뒤 앱을 완전히
        종료한다. 트레이 아이콘이 살아 있으면 Qt 이벤트 루프가 유지되어
        self.close() 만으로는 프로세스가 끝나지 않으므로 quit() 를 명시한다.
        """
        self.close()
        QApplication.quit()

    def _on_toggle_tray_option(self, checked: bool):
        """Options → Minimize to tray 토글. 상태만 갱신(다음 최소화부터 적용)."""
        self._minimize_to_tray = bool(checked)
        if not checked and self._tray is not None and self._tray.isVisible():
            # 옵션을 끄는 순간 창이 트레이에 숨어 있으면 되돌린다(잠김 방지).
            self._restore_from_tray()

    def changeEvent(self, event):
        """창 상태 변화 감지(트레이 최소화 + 언어 전환).

        - WindowStateChange: 옵션이 켜져 있고 최소화되면 창을 숨기고 트레이로.
          macOS 는 Dock 최소화 관례라 자동 트레이 이동만 비활성. 트레이 없으면
          무동작.
        - LanguageChange: install_translator 후 Qt 가 흘리는 이벤트. 정적 UI
          문자열을 새 언어로 다시 세팅(_retranslate_ui).
        - ActivationChange: macOS 에 도움말 메뉴를 알린다(D137). 메뉴 막대는 창이
          활성화될 때 채워지므로 다음 이벤트 루프로 미룬다.
        """
        etype = event.type()
        if etype == QEvent.Type.WindowStateChange:
            if (self._minimize_to_tray
                    and self._tray is not None
                    and not sys.platform.startswith("darwin")
                    and self.isMinimized()):
                # 최소화 순간 트레이로: 아이콘 표시 후 창 숨김. hide 는 다음
                # 이벤트 루프로 미뤄 상태 전이 도중 충돌을 피한다.
                self._tray.show()
                from PySide6.QtCore import QTimer
                QTimer.singleShot(0, self.hide)
        elif etype == QEvent.Type.LanguageChange:
            self._retranslate_ui()
        elif (etype == QEvent.Type.ActivationChange and sys.platform == "darwin"
                and self.isActiveWindow()):
            from PySide6.QtCore import QTimer
            QTimer.singleShot(0, lambda: register_macos_help_menu(self.menu_help.title()))
        super().changeEvent(event)

    # --- 설정(컬럼폭·정렬·창 기하·로그·트레이) 저장/복원 ---

    def _load_log_config(self):
        """QSettings 에서 로그 on/off·경로를 복원한다(시작 시)."""
        s = self._settings
        c = self._log_config
        c.error_enabled = s.value("logs/error_enabled", False, type=bool)
        c.error_path = s.value("logs/error_path", "", type=str) or _default_log_path("error")
        c.analysis_enabled = s.value("logs/analysis_enabled", False, type=bool)
        c.analysis_path = (s.value("logs/analysis_path", "", type=str)
                           or _default_log_path("analysis"))
        c.change_enabled = s.value("logs/change_enabled", False, type=bool)
        c.change_path = s.value("logs/change_path", "", type=str) or _default_log_path("change")

    def _load_tray_config(self):
        """QSettings 에서 트레이 옵션(minimize_to_tray)을 복원한다(기본 꺼짐)."""
        self._minimize_to_tray = self._settings.value(
            "tray/minimize_to_tray", False, type=bool)

    def _on_open_logs(self):
        """Options → Logs...: 로그 설정 다이얼로그를 연다."""
        dlg = LogsDialog(self._log_config, self)
        dlg.exec()

    def _on_help(self):
        """Help → Gain dB Help(F1): 도움말 창을 열거나, 이미 열려 있으면 앞으로 가져온다."""
        if self._help_window is None:
            # 도움말의 단축키 표에 보일 액션. 숨긴 액션(Maximizing)은 표에서도 빠진다.
            self._help_window = HelpWindow([
                self.act_add_files, self.act_add_folder, self.act_analyze, self.act_gain,
                self.act_album_analyze, self.act_album_gain, self.act_constant_gain,
                self.act_max_amp_analysis, self.act_max_noclip_each,
                self.act_max_noclip_album, self.act_select_all, self.act_select_none,
                self.act_invert_selection, self.act_clear, self.act_help], self)
            self._help_window.render_text(self._ffmpeg_help_url())
        self._help_window.show()
        self._help_window.raise_()
        self._help_window.activateWindow()

    def _on_about(self):
        """Help → About: 프로그램 정보 다이얼로그를 연다."""
        dlg = AboutDialog(self)
        dlg.exec()

    def _safe_log(self, func, *args):
        """로그 기록을 호출하되 실패해도 작업을 막지 않는다(상태바로만 안내).

        로그는 부가 기능이라, 파일 쓰기 실패가 분석/적용/undo 본작업을 중단시켜서는
        안 된다(로그 실패 시 안내만 하고 처리는 계속). LogWriteError 를 잡아
        상태바에 한 줄 남기고 넘어간다. 로그 메시지 자체는 영문 고정(합의).
        """
        try:
            func(*args)
        except LogWriteError as exc:
            self.statusBar().showMessage(_fill(self.tr("Log write failed: %1"), exc))

    def _default_column_width(self, cdef) -> int:
        """숫자 컬럼은 두 줄 머리글의 긴 줄+여백·정렬 화살표 30px 과 값("-12.0") 폭 중 큰 값(D115)."""
        if cdef.index == Col.NAME:
            return cdef.default_width
        header = self.model.headerData(int(cdef.index), Qt.Orientation.Horizontal)
        fm = self.table.horizontalHeader().fontMetrics()
        text = max(fm.horizontalAdvance(line) for line in header.split("\n"))
        value = self.table.fontMetrics().horizontalAdvance("-12.0") + 16
        return max(cdef.default_width, text + 30, value)

    def _fit_header_widths(self):
        """머리글보다 좁은 숫자 컬럼만 넓힌다(언어 변경·저장 폭 복원·컬럼 보이기 뒤, D111).

        사용자가 더 넓혀 둔 폭은 그대로 둔다. 숨긴 컬럼은 보일 때 다시 부른다.
        넓힌 컬럼이 있으면 True(언어 변경 때 창도 넓힐지 정한다, D117).
        """
        fm = self.table.horizontalHeader().fontMetrics()
        widened = False
        for cdef in COLUMNS:
            col = int(cdef.index)
            if cdef.index == Col.NAME or self.table.isColumnHidden(col):
                continue
            header = self.model.headerData(col, Qt.Orientation.Horizontal)
            need = max(fm.horizontalAdvance(line) for line in header.split("\n")) + 30
            if self.table.columnWidth(col) < need:
                self.table.setColumnWidth(col, need)
                widened = True
        return widened

    def _default_window_extent(self) -> tuple[int, int]:
        """가로 스크롤이 생기지 않는 창 폭과 황금비(폭/1.618) 높이."""
        total = sum(self.table.columnWidth(int(cdef.index)) for cdef in COLUMNS)
        layout = self.centralWidget().layout().contentsMargins()
        margins = self.contentsMargins()
        extra = (self.table.frameWidth() * 2
                 + self.table.verticalScrollBar().sizeHint().width()
                 + layout.left() + layout.right() + margins.left() + margins.right() + 4)
        width = total + extra
        return width, round(width / 1.618)

    def _default_window_size(self):
        """저장된 geometry 가 없을 때의 처음 창 크기. 화면보다 크면 줄인다."""
        width, height = self._default_window_extent()
        avail = self.screen().availableGeometry()
        self.resize(min(width, avail.width()), min(height, avail.height()))

    def _restore_settings(self):
        """QSettings 에서 창 기하·컬럼폭·정렬 상태를 복원한다(시작 시).

        저장 매체·키는 우리 독립 결정이고 "재기동 시 폭·창 크기·정렬 복원"
        동작만 제공한다. 컬럼폭은 저장 시점 컬럼 수(columns/count)가 현재
        COLUMN_COUNT 와 다르면 통째로 건너뛰어(스키마 불일치 방어)
        default_width 초기값을 유지한다.
        """
        current = self._settings.value("layout/version", 0, type=int) == _LAYOUT_VERSION
        geo = self._settings.value("window/geometry")
        if current and isinstance(geo, QByteArray) and not geo.isEmpty():
            self.restoreGeometry(geo)
        else:
            self._default_window_size()

        saved_count = self._settings.value("columns/count", type=int)
        if current and saved_count == COLUMN_COUNT:
            for cdef in COLUMNS:
                key = f"columns/width_{int(cdef.index)}"
                w = self._settings.value(key, type=int)
                if w and w > 0:
                    self.table.setColumnWidth(int(cdef.index), w)
            self._fit_header_widths()  # 다른 언어에서 저장된 폭이면 머리글이 잘린다

        # 정렬 복원. sortByColumn 재생 -> 프록시/QCollator/None 뒤로 정책이
        # 그대로 태워진다. 저장값 없으면 NAME 오름 유지.
        sort_col = self._settings.value("sort/column", type=int)
        # 컬럼 구성이 바뀌었으면(1.3 Max Noclip Gain 추가 등) 저장된 번호가 다른 컬럼을 가리킨다
        if sort_col is not None and saved_count == COLUMN_COUNT and 0 <= sort_col < COLUMN_COUNT:
            order_val = self._settings.value("sort/order", type=int)
            order = (Qt.SortOrder.DescendingOrder if order_val == 1
                     else Qt.SortOrder.AscendingOrder)
            self.table.sortByColumn(sort_col, order)

    def _save_settings(self):
        """창 기하·컬럼폭·정렬·로그·트레이 설정을 QSettings 에 저장한다(창 닫기 시).

        저장 매체·키는 우리 독립 결정이다. 언어(i18n/language)는 선택 순간
        save_language 가 저장하므로 여기선 안 한다.
        """
        self._settings.setValue("layout/version", _LAYOUT_VERSION)
        self._settings.setValue("window/geometry", self.saveGeometry())

        self._settings.setValue("columns/count", COLUMN_COUNT)
        for cdef in COLUMNS:
            key = f"columns/width_{int(cdef.index)}"
            self._settings.setValue(key, self.table.columnWidth(int(cdef.index)))

        header = self.table.horizontalHeader()
        self._settings.setValue("sort/column", header.sortIndicatorSection())
        order = header.sortIndicatorOrder()
        self._settings.setValue(
            "sort/order", 1 if order == Qt.SortOrder.DescendingOrder else 0)

        c = self._log_config
        self._settings.setValue("logs/error_enabled", c.error_enabled)
        self._settings.setValue("logs/error_path", c.error_path)
        self._settings.setValue("logs/analysis_enabled", c.analysis_enabled)
        self._settings.setValue("logs/analysis_path", c.analysis_path)
        self._settings.setValue("logs/change_enabled", c.change_enabled)
        self._settings.setValue("logs/change_path", c.change_path)

        self._settings.setValue(
            "tray/minimize_to_tray", self._minimize_to_tray)

    def _reset_column_widths(self):
        """모든 컬럼폭을 기본 폭으로 되돌린다."""
        for cdef in COLUMNS:
            self.table.setColumnWidth(int(cdef.index), self._default_column_width(cdef))
        self.statusBar().showMessage(self.tr("Column widths reset to defaults"))

    # --- Album 씨앗 관리 ---

    def _invalidate_album_seeds(self):
        """앨범 씨앗을 통째로 비운다(파일 목록이 바뀌어 그룹 구성이 달라질 때).

        앨범 dB 는 그룹 전체 곡의 히스토그램 합에 의존하므로, 목록이 바뀌면
        부분 무효화보다 전체 무효화가 정확하다. target 변경은 raw 에 영향이
        없어 여기서 부르지 않는다(표시만 recompute).
        """
        self._album_raws.clear()

    # --- 진행바 세분 합산 헬퍼 ---

    def _set_batch_progress(self, done: int, fraction: float):
        """분석/적용 진행바를 세분 합산 값으로 설정한다."""
        frac = 0.0 if fraction < 0.0 else (1.0 if fraction > 1.0 else fraction)
        self.progress.setValue(int((done + frac) * _PROGRESS_SCALE))

    def _show_summary(self, parts: list[str], cancelled: bool) -> None:
        """작업 완료 요약을 상태바에 보인다. 취소됐으면 머리말을 붙인다."""
        msg = ", ".join(parts)
        self.statusBar().showMessage(
            _fill(self.tr("Cancelled - %1"), msg) if cancelled else msg)

    def _batch_status(self, verb: str, done: int) -> str:
        """작업 중 상태바 문구: "verb k/N - 파일명 - NN.N%".

        verb 는 이미 tr() 된 동사/명사 문자열(호출자가 self.tr 로 넘김). tr 을
        f-string 안에 쓰면 lupdate 가 찾지 못하므로 문장 단위 tr + _fill 을 쓴다.
        """
        msg = f"{verb} {done}/{self._batch_total}"
        if self._current_name:
            msg += f" - {self._current_name}"
            msg += f" - {self._current_fraction * 100.0:.1f}%"
        return msg

    # --- 상태 갱신 ---

    def _is_busy(self) -> bool:
        return self._worker is not None

    def _has_pending(self) -> bool:
        """목록에 태그 스캔 미시도(Rescan 대상) 행이 하나라도 있는지."""
        for r in range(self.model.row_count()):
            fr = self.model.get_row(r)
            if fr is not None and fr.needs_tag_scan():
                return True
        return False

    def _update_action_states(self, *args):
        busy = self._is_busy()
        has_rows = self.model.rowCount() > 0
        self.act_add_files.setEnabled(not busy)
        self.act_add_folder.setEnabled(not busy)
        self.act_analyze.setEnabled(has_rows and not busy)
        self.act_gain.setEnabled(has_rows and not busy)
        self.act_album_analyze.setEnabled(has_rows and not busy)
        self.act_album_gain.setEnabled(has_rows and not busy)
        self.act_constant_gain.setEnabled(has_rows and not busy)
        self.act_max_amp_analysis.setEnabled(has_rows and not busy)
        for act in (self.act_select_all, self.act_select_none, self.act_invert_selection):
            act.setEnabled(not busy)  # 원본도 작업 중에는 선택 메뉴를 끈다(D117)
        self.act_max_noclip_each.setEnabled(has_rows and not busy)
        self.act_max_noclip_album.setEnabled(has_rows and not busy)
        self.act_clear.setEnabled(has_rows and not busy)
        self.spin_target.setEnabled(not busy)  # 작업은 시작할 때의 목표로 계산한다
        self._update_selection_actions()

        if busy:
            if self._worker_kind == "scan":
                self.btn_action.setText(self.tr("Pause"))
            else:
                self.btn_action.setText(self.tr("Cancel"))
            self.btn_action.setEnabled(True)
        else:
            if self._has_pending():
                self.btn_action.setText(self.tr("Rescan"))
                self.btn_action.setEnabled(True)
            else:
                self.btn_action.setText(self.tr("Cancel"))
                self.btn_action.setEnabled(False)

        if not busy:
            self.statusBar().showMessage(
                self.tr("%n file(s)", "", self.model.rowCount()))

    def _update_selection_actions(self, *args):
        """선택 행에만 동작하는 메뉴는 선택이 있을 때만 켠다(상태바는 건드리지 않음)."""
        enable = self.table.selectionModel().hasSelection() and not self._is_busy()
        self.act_clear_analysis.setEnabled(enable)
        self.act_undo.setEnabled(enable)

    # --- 겸용 버튼 클릭(Pause / Cancel / Rescan 분기) ---

    def _on_action_button(self):
        """진행바 옆 겸용 버튼. 현재 상태에 따라 pause/cancel/rescan."""
        if self._is_busy():
            if self._worker is not None:
                self._worker.request_cancel()
                self.btn_action.setEnabled(False)
                if self._worker_kind == "scan":
                    self.statusBar().showMessage(
                        self.tr("Pausing after current file..."))
                else:
                    self.statusBar().showMessage(self.tr("Cancelling..."))
            return
        self._start_tag_scan(self._pending_paths())

    # --- 대상 행 결정 ---

    def _pending_paths(self) -> list[str]:
        """태그 스캔 미시도(Rescan 대상) 행들의 경로."""
        paths = []
        for r in range(self.model.row_count()):
            fr = self.model.get_row(r)
            if fr is not None and fr.needs_tag_scan():
                paths.append(fr.path)
        return paths

    def _target_source_rows(self) -> list[int]:
        """작업 대상 모델 행 인덱스. 선택 행이 있으면 그것, 없으면 전체."""
        sel = self.table.selectionModel().selectedRows()
        if sel:
            return [self.proxy.mapToSource(idx).row() for idx in sel]
        return list(range(self.model.row_count()))

    def _selected_source_rows(self) -> list[int]:
        """선택된 행의 원본 모델 인덱스만 반환(선택 없으면 빈 리스트)."""
        sel = self.table.selectionModel().selectedRows()
        return [self.proxy.mapToSource(idx).row() for idx in sel]

    # --- 태그 스캔 워커 시작 ---

    def _start_tag_scan(self, paths: list[str]):
        """주어진 경로들의 태그를 백그라운드로 스캔한다(파일 추가 시 태그 채우기)."""
        if self._is_busy() or not paths:
            self._update_action_states()
            return
        target_db = self.spin_target.value()
        total = self.model.row_count()
        self._scan_offset = total - len(paths)
        self._scan_total = total
        self._scanned_count = 0
        self._worker = TagScanWorker(paths, target_db, self)
        self._worker_kind = "scan"
        self._worker.current.connect(self._on_scan_current)
        self._worker.progress.connect(self._on_scan_progress)
        self._worker.row_done.connect(self._on_scan_row_done)
        self._worker.done.connect(self._on_scan_finished)

        self.progress.setRange(0, total)
        self.progress.setValue(self._scan_offset)
        self._update_action_states()
        self.statusBar().showMessage(
            _fill(self.tr("Scanning tags %1/%2"), self._scan_offset, total))
        self._worker.start()

    # --- 파일 추가 공통 ---

    def _add_from(self, paths):
        if self._is_busy():
            self.statusBar().showMessage(
                self.tr("Busy - wait for the current task"))
            return
        mp3s = collect_mp3_paths(paths, recurse=True)
        if not mp3s:
            self.statusBar().showMessage(self.tr("No .mp3 files found"))
            return
        new_rows = self.model.add_paths(mp3s)
        if not new_rows:
            self.statusBar().showMessage(
                _fill(self.tr("No new files, %1 total"), self.model.rowCount()))
            return
        # 파일 목록이 바뀌었으니 앨범 씨앗을 통째로 무효화.
        self._invalidate_album_seeds()
        if self.act_recalc_tags.isChecked():
            # 원본 Re-calculate: 추가 때 태그를 읽지 않아 적용 때 새로 분석한다 (D073).
            for r in new_rows:
                self.model.get_row(r).tag_scanned = True
            self.statusBar().showMessage(_fill(
                self.tr("Added %1 file(s), %2 total"),
                len(new_rows), self.model.rowCount()))
            self._update_action_states()
            return
        self.statusBar().showMessage(_fill(
            self.tr("Added %1 file(s), %2 total - scanning tags..."),
            len(new_rows), self.model.rowCount()))
        self._start_tag_scan(self._pending_paths())

    # --- 툴바/메뉴 액션 ---

    def _on_add_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, self.tr("Add MP3 files"), "",
            self.tr("MP3 files (*.mp3);;All files (*.*)")
        )
        if files:
            self._add_from(files)

    def _on_add_folder(self):
        folder = QFileDialog.getExistingDirectory(self, self.tr("Add folder"))
        if folder:
            self._add_from([folder])

    def _ffmpeg_help_url(self) -> str:
        return _FFMPEG_HELP_URL.get(self._current_language, _FFMPEG_HELP_URL["en"])

    def _ffmpeg_missing(self) -> bool:
        """분석 시작 전 ffmpeg 확인(F6). 없으면 안내 대화상자를 한 번 띄우고 True."""
        try:
            find_ffmpeg()
        except DecodeError as exc:
            url = self._ffmpeg_help_url()
            QMessageBox.warning(
                self, self.tr("ffmpeg not found"),
                self.tr("Analysis needs ffmpeg and ffprobe, but they were not found.")
                + "<br><br>" + html.escape(str(exc)) + "<br><br>"
                + f'<a href="{url}">' + self.tr("How to install ffmpeg") + "</a>",
            )
            return True
        return False

    def _on_analyze(self):
        if self._is_busy():
            return

        paths = []
        for r in self._target_source_rows():
            fr = self.model.get_row(r)
            if fr is None:
                continue
            if fr.needs_analysis():
                paths.append(fr.path)
            elif not fr.analysis_logged:
                # 원본처럼 이미 값이 있는 파일도 분석 로그에 남긴다(디코딩 없음, D067). 행당 한 번(D076).
                self._log_track_result(fr.path, fr.result)
                fr.analysis_logged = True

        if not paths:
            self.statusBar().showMessage(self.tr(
                "Nothing to analyze (all selected files already have values)"
            ))
            return

        if self._ffmpeg_missing():
            return

        target_db = self.spin_target.value()
        self._analyzed_count = 0
        self._failed_count = 0
        self._batch_total = len(paths)
        self._current_name = ""
        self._current_fraction = 0.0
        self._progress_base = 0
        self._album_applying = False
        self._worker = AnalyzeWorker(paths, target_db, self)
        self._worker_kind = "analyze"
        self._worker.current.connect(self._on_analyze_current)
        self._worker.file_progress.connect(self._on_analyze_file_progress)
        self._worker.progress.connect(self._on_worker_progress)
        self._worker.row_done.connect(self._on_worker_row_done)
        self._worker.failed.connect(self._on_worker_failed)
        self._worker.done.connect(self._on_worker_finished)

        self.progress.setRange(0, len(paths) * _PROGRESS_SCALE)
        self.progress.setValue(0)
        self._update_action_states()
        self.statusBar().showMessage(
            _fill(self.tr("Analyzing %1 file(s)..."), len(paths)))
        self._worker.start()

    def _on_gain(self):
        """Track Gain 적용. ApplyWorker 로 위임한다."""
        if self._is_busy():
            return

        rows = self._target_source_rows()
        target_db = self.spin_target.value()
        paths = []
        seed_results = {}
        for r in rows:
            fr = self.model.get_row(r)
            if fr is None or self._tag_zero_step(fr, target_db):
                continue
            paths.append(fr.path)
            seed_results[fr.path] = fr.result

        if not paths:
            self.statusBar().showMessage(self.tr(
                "Nothing to apply (all target files already at target)"
            ))
            return

        # 미분석 행은 워커가 먼저 분석(디코딩)하므로 그때만 ffmpeg 를 확인한다.
        unanalyzed = any(self.model.get_row(r).needs_analysis() for r in rows
                         if self.model.get_row(r) is not None)
        if unanalyzed and self._ffmpeg_missing():
            return

        self._analyzed_count = 0
        self._applied_count = 0
        self._failed_count = 0
        self._batch_total = len(paths)
        self._current_name = ""
        self._current_fraction = 0.0
        self._progress_base = 0
        self._album_applying = False
        self._worker = ApplyWorker(paths, target_db, seed_results, self,
                                   save_timestamp=self.act_preserve_time.isChecked(),
                                   track_no_clip=self.act_track_no_clip.isChecked())
        self._worker_kind = "apply"
        self._worker.current.connect(self._on_apply_current)
        self._worker.file_progress.connect(self._on_apply_file_progress)
        self._worker.progress.connect(self._on_apply_progress)
        self._worker.row_analyzed.connect(self._on_apply_analyzed)
        self._worker.row_applied.connect(self._on_apply_applied)
        self._worker.failed.connect(self._on_worker_failed)
        self._worker.done.connect(self._on_apply_finished)

        self.progress.setRange(0, len(paths) * _PROGRESS_SCALE)
        self.progress.setValue(0)
        self._update_action_states()
        self.statusBar().showMessage(
            _fill(self.tr("Applying gain to %1 file(s)..."), len(paths)))
        self._worker.start()

    # --- Album Analysis / Album Gain 핸들러 ---

    def _on_album_analyze(self):
        """Album Analysis. 선택(없으면 전체) 전부 분석."""
        if self._is_busy():
            return

        rows = self._target_source_rows()
        paths = []
        for r in rows:
            fr = self.model.get_row(r)
            if fr is not None:
                paths.append(fr.path)

        if not paths:
            self.statusBar().showMessage(self.tr("No files to analyze"))
            return

        if self._ffmpeg_missing():
            return

        each_folder = self.act_each_folder_album.isChecked()
        groups = group_by_album(paths, each_folder_is_album=each_folder)

        target_db = self.spin_target.value()
        self._analyzed_count = 0
        self._failed_count = 0
        self._batch_total = len(paths)
        self._current_name = ""
        self._current_fraction = 0.0
        self._progress_base = 0
        self._album_applying = False
        self._worker = AlbumAnalyzeWorker(groups, target_db, self)
        self._worker_kind = "album_analyze"
        self._worker.current.connect(self._on_analyze_current)
        self._worker.file_progress.connect(self._on_analyze_file_progress)
        self._worker.progress.connect(self._on_worker_progress)
        self._worker.row_done.connect(self._on_worker_row_done)
        self._worker.failed.connect(self._on_worker_failed)
        self._worker.done.connect(self._on_worker_finished)
        self._worker.row_raw.connect(self._on_album_row_raw)
        self._worker.album_done.connect(self._on_album_group_done)

        self.progress.setRange(0, len(paths) * _PROGRESS_SCALE)
        self.progress.setValue(0)
        self._update_action_states()
        self.statusBar().showMessage(_fill(
            self.tr("Analyzing %1 file(s) in %2 album(s)..."), len(paths), len(groups)))
        self._worker.start()

    def _tag_zero_step(self, fr, target_db) -> bool:
        """원본 GUI처럼 태그에 이미 있는 값이 0 스텝이면 건너뛴다(D107).

        no-clip이 켜져 있고 클리핑 없는 최대 스텝이 음수면 낮춰야 하므로 건너뛰지 않는다.
        """
        res = fr.result
        if not fr.from_tag or not res or res.get("status") != "ok":
            return False
        if res.get("target_db") != target_db:
            res = recompute_target(res, target_db)
        if res.get("steps") != 0:
            return False
        peak = res.get("peak")
        return not (self.act_track_no_clip.isChecked() and peak is not None
                    and track_no_clip_steps(0, peak) < 0)

    def _on_album_gain(self):
        """Album Gain 적용. AlbumApplyWorker 위임."""
        if self._is_busy():
            return

        rows = self._target_source_rows()
        paths = []
        for r in rows:
            fr = self.model.get_row(r)
            if fr is not None:
                paths.append(fr.path)

        if not paths:
            self.statusBar().showMessage(self.tr("No files to apply"))
            return

        each_folder = self.act_each_folder_album.isChecked()
        groups = group_by_album(paths, each_folder_is_album=each_folder)
        # 대상 경로에 해당하는 씨앗만 추려 넘긴다(나머지는 워커가 분석).
        seed_raws = {p: self._album_raws[p]
                     for p in paths if p in self._album_raws}
        # 히스토그램 씨앗이 없는 곡은 워커가 분석(디코딩)하므로 그때만 ffmpeg 를 확인한다.
        if any("histogram" not in seed_raws.get(p, {}) for p in paths) \
                and self._ffmpeg_missing():
            return

        target_db = self.spin_target.value()
        self._analyzed_count = 0
        self._applied_count = 0
        self._failed_count = 0
        self._batch_total = len(paths)
        self._current_name = ""
        self._current_fraction = 0.0
        self._progress_base = 0
        self._album_applying = False
        self._worker = AlbumApplyWorker(groups, target_db, seed_raws, self,
                                        save_timestamp=self.act_preserve_time.isChecked())
        self._worker_kind = "album_apply"
        # Track Gain 과 의미가 같은 시그널은 기존 슬롯 재사용.
        self._worker.current.connect(self._on_apply_current)
        self._worker.file_progress.connect(self._on_apply_file_progress)
        self._worker.progress.connect(self._on_apply_progress)
        self._worker.apply_progress.connect(self._on_album_apply_count)
        self._worker.row_analyzed.connect(self._on_apply_analyzed)
        self._worker.row_applied.connect(self._on_apply_applied)
        self._worker.failed.connect(self._on_worker_failed)
        self._worker.done.connect(self._on_apply_finished)

        self.progress.setRange(0, len(paths) * _PROGRESS_SCALE)
        self.progress.setValue(0)
        self._update_action_states()
        self.statusBar().showMessage(_fill(
            self.tr("Applying album gain to %1 file(s) in %2 album(s)..."),
            len(paths), len(groups)))
        self._worker.start()

    def _on_clear(self):
        """Clear 버튼/단축키: 목록 전체 삭제."""
        if self._is_busy():
            return
        self.model.clear()
        self._invalidate_album_seeds()

    def _on_delete_selected(self):
        """Delete 키: 선택 행만 삭제. 선택 없으면 무동작."""
        if self._is_busy():
            return
        rows = self._selected_source_rows()
        if rows:
            self.model.remove_rows(rows)
            self._invalidate_album_seeds()

    def _on_double_click(self, index: QModelIndex):
        """더블클릭한 곡을 OS 기본 앱으로 연다."""
        if not index.isValid():
            return
        r = self.proxy.mapToSource(index).row()
        self._play_row(r)

    def _play_row(self, r: int):
        """모델 행 r 의 파일을 기본 앱으로 연다(더블클릭·팝업 Play 공용)."""
        fr = self.model.get_row(r)
        if fr is None:
            return
        if not os.path.exists(fr.path):
            self.statusBar().showMessage(_fill(self.tr("File not found: %1"), fr.path))
            return
        try:
            open_with_default_app(fr.path)
        except Exception as exc:
            self.statusBar().showMessage(_fill(self.tr("Could not open file: %1"), exc))

    def _on_target_changed(self, value):
        # 목표가 바뀌면 값이 있는 전 행을 재계산해 다시 표시(재분석 없음).
        # 씨앗(_album_raws)은 target 에 무관하므로 무효화하지 않는다.
        for r in range(self.model.row_count()):
            fr = self.model.get_row(r)
            if fr is None or not fr.result:
                continue
            if fr.result.get("status") != "ok":
                continue
            fr.result = recompute_target(fr.result, value)
            self.model.row_changed(r)
        self.statusBar().showMessage(
            _fill(self.tr("Target set to %1 dB"), f"{value:.1f}"))

    # --- 우클릭 팝업 표시 + 항목 핸들러 ---

    def _show_context_menu(self, global_pos):
        """우클릭 팝업을 선택·busy 상태에 맞춰 활성화한 뒤 표시."""
        has_sel = len(self.table.selectionModel().selectedRows()) > 0
        busy = self._is_busy()
        enable = has_sel and not busy
        self.ctx_clear_analysis.setEnabled(enable)
        self.ctx_undo.setEnabled(enable)
        self.ctx_remove_tags.setEnabled(enable)
        self.ctx_play.setEnabled(enable)
        self.ctx_menu.exec(global_pos)

    def _on_ctx_clear_analysis(self):
        """선택 행의 표시값만 리셋(파일 미변경)."""
        if self._is_busy():
            return
        rows = self._selected_source_rows()
        for r in rows:
            fr = self.model.get_row(r)
            if fr is not None:
                fr.clear_result()
                self.model.row_changed(r)
        # 이 행들의 씨앗은 이제 표시와 어긋나므로 통째로 무효화(단순·안전).
        if rows:
            self._invalidate_album_seeds()
        self._update_action_states()
        if rows:
            self.statusBar().showMessage(
                _fill(self.tr("Cleared analysis of %1 file(s)"), len(rows)))

    def _on_ctx_undo(self):
        """선택 행의 게인 변경을 undo(파일 변경)."""
        self._start_file_action("undo")

    def _on_ctx_remove_tags(self):
        """선택 행의 mp3gain 태그 제거(파일 변경). undo 정보도 사라지므로 먼저 묻는다."""
        count = len(self._selected_source_rows())
        answer = QMessageBox.question(
            self, self.tr("Remove Tags from Files"),
            _fill(self.tr("Remove tags from %1 file(s)? The undo information is "
                          "removed too, so gain changes can no longer be undone."), count),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if answer == QMessageBox.StandardButton.Yes:
            self._start_file_action("remove_tags")

    def _on_ctx_play(self):
        """선택 행(들)을 기본 앱으로 연다."""
        for r in self._selected_source_rows():
            self._play_row(r)

    # --- 파일 액션 워커(undo / remove_tags) 시작 ---

    def _invert_selection(self):
        """선택된 행은 풀고 나머지를 선택한다(원본 Invert selection)."""
        model = self.table.model()
        if model.rowCount() == 0:
            return
        rows = QItemSelection(model.index(0, 0),
                              model.index(model.rowCount() - 1, model.columnCount() - 1))
        self.table.selectionModel().select(
            rows, QItemSelectionModel.SelectionFlag.Toggle | QItemSelectionModel.SelectionFlag.Rows)

    def _apply_maximizing(self):
        """Maximizing 기능 메뉴와 Max Noclip Gain 컬럼을 옵션에 맞춰 보이거나 숨긴다."""
        on = self.act_maximizing.isChecked()
        for act in (self.act_max_amp_analysis, self.act_max_noclip_each,
                    self.act_max_noclip_album):
            act.setVisible(on)
        self.table.setColumnHidden(int(Col.MAX_NOCLIP), not on)
        self._fit_header_widths()  # 숨긴 동안 언어가 바뀌었을 수 있다
        if self._help_window is not None:  # 단축키 표의 줄 수가 달라진다
            self._help_window.render_text(self._ffmpeg_help_url())

    def _on_toggle_maximizing(self, on: bool):
        if on:  # 원본처럼 켤 때 한 번 안내한다
            QMessageBox.information(self, self.tr("Note on Maximizing"), self.tr(
                "Maximizing raises each file as far as it can go without clipping. "
                "It is not volume normalizing: maximized files can still sound "
                "louder or quieter than each other. Use Track Gain or Album Gain "
                "to make volumes even."))
        self._apply_maximizing()
        if on:
            self._widen_to_fit()

    def _widen_to_fit(self):
        """컬럼이 넓어졌으면 가로 스크롤이 없어지는 폭까지 창을 넓힌다(최대화 아님, 화면 안, D115·D117)."""
        if self.isMaximized():
            return
        width = min(self._default_window_extent()[0],
                    self.screen().availableGeometry().width())
        if width > self.width():
            self.resize(width, self.height())

    def _on_max_amp_analysis(self):
        """Max No-clip analysis: 음량 분석 없이 최대 진폭만 구한다(선택 행, 없으면 전체).

        원본처럼 진폭을 아직 모르는 파일만 분석한다(D109).
        """
        if self._is_busy():
            return
        rows = [r for r in self._target_source_rows()
                if self.model.get_row(r) is not None
                and (self.model.get_row(r).result or {}).get("peak") is None]
        if not rows:
            self.statusBar().showMessage(self.tr("No files to analyze"))
            return
        if self._ffmpeg_missing():
            return
        self._start_file_action("max_amp", rows)

    def _on_max_noclip(self, album: bool):
        """Max No-clip 적용(선택 행, 없으면 전체). 앨범이면 묶음 최솟값을 묶음 전체에 쓴다."""
        if self._is_busy():
            return
        rows = [r for r in self._target_source_rows() if self.model.get_row(r) is not None]
        peaks = {}
        for r in rows:
            fr = self.model.get_row(r)
            if fr.result and fr.result.get("peak") is not None:
                peaks[fr.path] = fr.result["peak"]
        paths = [self.model.get_row(r).path for r in rows]
        if any(p not in peaks for p in paths) and self._ffmpeg_missing():
            return
        if album:
            groups = list(group_by_album(
                paths, each_folder_is_album=self.act_each_folder_album.isChecked()).values())
        else:
            groups = [[p] for p in paths]
        self._start_file_action("max_noclip", rows, groups=groups, peaks=peaks)

    def _on_constant_gain(self):
        """Apply Constant Gain: 대화상자에서 고른 스텝을 분석 없이 적용(선택 행, 없으면 전체)."""
        if self._is_busy():
            return
        dlg = ConstantGainDialog(self)
        if dlg.exec() != QDialog.DialogCode.Accepted or dlg.steps() == 0:
            return
        self._start_file_action("constant", self._target_source_rows(),
                                steps=dlg.steps(), channel=dlg.channel())

    def _start_file_action(self, action: str, rows=None, steps=0, channel=None,
                           groups=None, peaks=None):
        """FileActionWorker(undo|remove_tags|constant)를 돌린다. rows 기본은 선택 행."""
        if self._is_busy():
            return
        if rows is None:
            rows = self._selected_source_rows()
        paths = []
        for r in rows:
            fr = self.model.get_row(r)
            if fr is not None:
                paths.append(fr.path)
        if not paths:
            self.statusBar().showMessage(self.tr("No files selected"))
            return

        self._action_done = 0
        self._failed_count = 0
        self._batch_total = len(paths)
        self._action_kind = action
        self._action_verb = {"undo": self.tr("Undoing"),
                             "constant": self.tr("Changing gain"),
                             "max_amp": self.tr("Finding max amplitude"),
                             "max_noclip": self.tr("Applying max no-clip gain")}.get(
                                 action, self.tr("Removing tags"))
        self._worker = FileActionWorker(paths, action, use_id3=False, parent=self,
                                        save_timestamp=self.act_preserve_time.isChecked(),
                                        steps=steps, channel=channel,
                                        groups=groups, peaks=peaks)
        self._worker_kind = "action"
        self._worker.current.connect(self._on_action_current)
        self._worker.progress.connect(self._on_action_progress)
        self._worker.row_undone.connect(self._on_action_undone)
        self._worker.row_gain_changed.connect(self._on_action_undone)  # 표시·로그 처리가 같다
        self._worker.row_max_amp.connect(self._on_action_max_amp)
        self._worker.row_tags_removed.connect(self._on_action_tags_removed)
        self._worker.failed.connect(self._on_worker_failed)
        self._worker.done.connect(self._on_file_action_finished)

        self.progress.setRange(0, len(paths))
        self.progress.setValue(0)
        self._update_action_states()
        self.statusBar().showMessage(_fill(
            {"undo": self.tr("Undoing %1 file(s)..."),
             "constant": self.tr("Applying constant gain to %1 file(s)..."),
             "max_amp": self.tr("Finding max amplitude of %1 file(s)..."),
             "max_noclip": self.tr("Applying max no-clip gain to %1 file(s)...")}.get(
                 action, self.tr("Removing tags from %1 file(s)...")), len(paths)))
        self._worker.start()

    # --- 태그 스캔 워커 슬롯 ---

    def _on_scan_current(self, path: str):
        done = self._scan_offset + self._scanned_count
        self.statusBar().showMessage(_fill(
            self.tr("Scanning tags %1/%2 - %3"),
            done, self._scan_total, os.path.basename(path)))

    def _on_scan_progress(self, done: int, total_in_batch: int):
        self._scanned_count = done
        overall_done = self._scan_offset + done
        self.progress.setValue(overall_done)

    def _on_scan_row_done(self, path: str, result: dict):
        r = self.model.find_row_by_path(path)
        if r is None:
            return
        fr = self.model.get_row(r)
        fr.set_tag_result(result)
        self.model.row_changed(r)

    def _on_scan_finished(self):
        cancelled = self._worker.was_cancelled if self._worker else False
        self._worker = None
        self._worker_kind = None
        self._update_action_states()
        done = self._scanned_count
        total = self.model.row_count()
        if cancelled:
            self.statusBar().showMessage(_fill(
                self.tr("Paused - scanned %1/%2 tag(s). Press Rescan to continue."),
                self._scan_offset + done, total))
        else:
            self.progress.setRange(0, total)
            self.progress.setValue(total)
            self.statusBar().showMessage(
                _fill(self.tr("Tag scan done - %1 file(s) total"), total))

    # --- 분석 워커 슬롯(Track Analysis + Album Analysis 공유) ---

    def _on_analyze_current(self, path: str):
        self._current_name = os.path.basename(path)
        self._current_fraction = 0.0
        self.statusBar().showMessage(
            self._batch_status(self.tr("Analyzing"), self._progress_base + 1))

    def _on_analyze_file_progress(self, fraction: float):
        self._current_fraction = fraction
        self._set_batch_progress(self._progress_base, fraction)
        self.statusBar().showMessage(
            self._batch_status(self.tr("Analyzing"), self._progress_base + 1))

    def _on_worker_progress(self, done: int, total: int):
        # 파일 하나 완료: 완료 곡 수(done)를 진행바 base 로 반영하고 내부 진행
        # 리셋. file_progress 와 이 슬롯이 같은 _progress_base 를 공유하므로
        # 진행바가 튀지 않는다(0<->실제값 왕복 해소).
        self._progress_base = done
        self._current_fraction = 0.0
        self._set_batch_progress(done, 0.0)

    def _on_worker_row_done(self, path: str, result: dict):
        # (이 슬롯이 카운트를 올림 -> Album 분석 카운트 0 고정 방지의 핵심.)
        self._analyzed_count += 1
        r = self.model.find_row_by_path(path)
        if r is None:
            return
        fr = self.model.get_row(r)
        fr.set_result(result)
        self.model.row_changed(r)
        self._log_track_result(path, result)
        fr.analysis_logged = True

    def _log_track_result(self, path: str, result: dict | None):
        """Analysis Log 에 Track dB·MaxAmp 한 줄(값이 있을 때만)."""
        if result and result.get("status") == "ok" and result.get("track_db") is not None:
            self._safe_log(
                log_analysis_track, self._log_config, path,
                result.get("track_db"), result.get("curr_max_amp") or 0.0)

    def _on_worker_failed(self, path: str, msg: str):
        self._failed_count += 1
        # Error Log: 오류 한 건 기록(행 유무와 무관하게 남긴다).
        self._safe_log(log_error, self._log_config, f"{path}: {msg}")
        r = self.model.find_row_by_path(path)
        if r is None:
            return
        fr = self.model.get_row(r)
        fr.mark_error(msg)
        self.model.row_changed(r)

    def _on_worker_finished(self):
        cancelled = self._worker.was_cancelled if self._worker else False
        self._worker = None
        self._worker_kind = None
        self.progress.setValue(0)
        self._current_name = ""
        self._current_fraction = 0.0
        self._update_action_states()
        done = self._analyzed_count
        failed = self._failed_count
        parts = [_fill(self.tr("Analyzed %1 file(s)"), done)]
        if failed:
            parts.append(_fill(self.tr("%1 failed"), failed))
        self._show_summary(parts, cancelled)

    # --- 앨범 고유 슬롯 ---

    def _on_album_row_raw(self, path: str, raw: dict):
        """앨범 곡 원재료를 씨앗으로 보관(Album Gain 재사용용). 모델 미변경."""
        self._album_raws[path] = raw

    def _on_album_group_done(self, key: str, agg: dict):
        """한 앨범 그룹의 집계 완료(Analysis Log 에 AlbumdB 기록).

        표시는 row_done(_on_worker_row_done)이 곡별로 처리한다. 여기서는 그룹의
        album_db 를 로그에만 남긴다(모델 미변경). 앨범 dB 는 그룹당 하나라
        그룹 단위로 한 줄(대표 key)만 남긴다 - 중복을 줄인 것(합의, 10.2
        로그 가독성).
        """
        if agg.get("status") == "ok" and agg.get("album_db") is not None:
            self._safe_log(
                log_analysis_album, self._log_config, str(key),
                agg.get("album_db"))

    # --- 적용 워커 슬롯(Track Gain + Album Gain 공유) ---

    def _on_apply_current(self, path: str):
        self._current_name = os.path.basename(path)
        self._current_fraction = 0.0
        if self._album_applying:
            return
        _label = (self.tr("Analyzing")
                  if isinstance(self._worker, AlbumApplyWorker)
                  else self.tr("Applying"))
        self.statusBar().showMessage(
            self._batch_status(_label, self._progress_base + 1))

    def _on_apply_file_progress(self, fraction: float):
        self._current_fraction = fraction
        self._set_batch_progress(self._progress_base, fraction)
        if self._album_applying:
            return
        _label = (self.tr("Analyzing")
                  if isinstance(self._worker, AlbumApplyWorker)
                  else self.tr("Applying"))
        self.statusBar().showMessage(
            self._batch_status(_label, self._progress_base + 1))

    def _on_apply_progress(self, done: int, total: int):
        self._progress_base = done
        self._current_fraction = 0.0
        self._set_batch_progress(done, 0.0)

    def _on_album_apply_count(self, done: int, total: int):
        # 앨범 게인 "적용" 구간 전용: 진행바는 분석에서 이미 100% 도달했으므로
        # 건드리지 않고, 상태바 카운트만 1..N 으로 다시 센다(2안). 이 슬롯이
        # 처음 오면 적용 구간 진입 -> _on_apply_current 가 상태바를 양보한다.
        self._album_applying = True
        self.statusBar().showMessage(
            self._batch_status(self.tr("Applying"), done))

    def _on_apply_analyzed(self, path: str, result: dict):
        """워커가 no_change 로 넘긴 행(코어가 이미 최신 태그로 판단해 파일을
        기록하지 않음). 파일 변경 없이 분석 결과 표시만 반영한다."""
        self._analyzed_count += 1
        r = self.model.find_row_by_path(path)
        if r is None:
            return
        fr = self.model.get_row(r)
        fr.set_result(result)
        self.model.row_changed(r)

    def _on_apply_applied(self, path: str, result: dict, steps: int = 0):
        """실제 게인이 적용된 행. shift 반영된 표시 dict 로 갱신 + Change Log.

        steps 는 워커가 실제 적용한 스텝(Track/Album 공유). Change Log 에
        steps × 정밀 dB 로 남긴다. steps==0 이면 log_change 가 내부에서
        no-op(변경 없음은 기록 안 함).
        """
        self._applied_count += 1
        r = self.model.find_row_by_path(path)
        if r is None:
            return
        fr = self.model.get_row(r)
        fr.mark_applied(result)
        self.model.row_changed(r)
        self._safe_log(log_change, self._log_config, path, steps)

    def _on_apply_finished(self):
        cancelled = self._worker.was_cancelled if self._worker else False
        self._worker = None
        self._worker_kind = None
        self.progress.setValue(0)
        self._current_name = ""
        self._current_fraction = 0.0
        # 파일의 음량이 바뀌어 앨범 씨앗은 옛 값이다. 다시 쓰면 게인이 두 번 적용된다.
        self._invalidate_album_seeds()
        self._update_action_states()
        applied = self._applied_count
        analyzed_only = self._analyzed_count
        failed = self._failed_count
        parts = [_fill(self.tr("Applied gain to %1 file(s)"), applied)]
        if analyzed_only:
            parts.append(_fill(self.tr("%1 already at target"), analyzed_only))
        if failed:
            parts.append(_fill(self.tr("%1 failed"), failed))
        self._show_summary(parts, cancelled)

    # --- 파일 액션 워커 슬롯(undo / remove_tags) ---

    def _on_action_current(self, path: str):
        self.statusBar().showMessage(
            f"{self._action_verb} {self._action_done}/{self._batch_total} - "
            f"{os.path.basename(path)}")

    def _on_action_progress(self, done: int, total: int):
        self.progress.setValue(done)

    def _on_action_undone(self, path: str, undo_steps: int):
        """undo 성공: 되돌린 스텝으로 표시를 갱신.

        Change Log 에 undo 스텝을 기록한다(undo 도 Change Log 로 남긴다).
        """
        self._action_done += 1
        r = self.model.find_row_by_path(path)
        if r is None:
            self._safe_log(log_change, self._log_config, path, undo_steps)
            return
        fr = self.model.get_row(r)
        if fr.result:  # 음량·진폭 중 아는 값만 옮긴다(shift_after_apply)
            fr.result = shift_after_apply(fr.result, undo_steps)
            self.model.row_changed(r)
        self._safe_log(log_change, self._log_config, path, undo_steps)

    def _on_action_max_amp(self, path: str, amp: dict):
        """최대 진폭만 갱신한다. 음량 값은 그대로 두고 clipping 표시만 새 진폭으로 다시 계산."""
        if self._action_kind == "max_amp":  # max_noclip 은 게인 변경 때 센다
            self._action_done += 1
        r = self.model.find_row_by_path(path)
        if r is None:
            return
        fr = self.model.get_row(r)
        res = dict(fr.result or {"status": "max_amp"})
        res.update({k: amp[k] for k in ("peak", "curr_max_amp", "min_gain", "max_gain")})
        fr.result = recompute_target(res, res.get("target_db", self.spin_target.value()))
        self.model.row_changed(r)

    def _on_action_tags_removed(self, path: str):
        """태그 제거 성공: 행 result 를 비워 미분석(빈칸) 복귀."""
        self._action_done += 1
        r = self.model.find_row_by_path(path)
        if r is None:
            return
        fr = self.model.get_row(r)
        fr.clear_result()
        self.model.row_changed(r)

    def _on_file_action_finished(self):
        cancelled = self._worker.was_cancelled if self._worker else False
        self._worker = None
        self._worker_kind = None
        self.progress.setValue(0)
        # 태그 제거로 표시가 바뀌었을 수 있어 앨범 씨앗을 무효화.
        self._invalidate_album_seeds()
        self._update_action_states()
        done = self._action_done
        failed = self._failed_count
        done_text = {"undo": self.tr("Undone %1 file(s)"),
                     "constant": self.tr("Changed gain of %1 file(s)"),
                     "max_amp": self.tr("Found max amplitude of %1 file(s)"),
                     "max_noclip": self.tr("Changed gain of %1 file(s)")}.get(
                         self._action_kind, self.tr("Removed tags from %1 file(s)"))
        parts = [_fill(done_text, done)]
        if failed:
            parts.append(_fill(self.tr("%1 failed"), failed))
        self._show_summary(parts, cancelled)

    # --- 드래그 앤 드롭 ---

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        if self._is_busy():
            event.ignore()
            return
        urls = event.mimeData().urls()
        paths = [u.toLocalFile() for u in urls if u.isLocalFile()]
        if paths:
            self._add_from(paths)
            event.acceptProposedAction()
        else:
            event.ignore()

    # --- 창 닫기: 설정 저장 + 실행 중 워커 안전 종료 ---

    def closeEvent(self, event):
        """창을 닫을 때 설정을 저장하고 실행 중인 워커를 취소·대기시킨 뒤 닫는다.

        X(닫기)는 실제 종료다(트레이로 보내지 않음). 트레이 아이콘이 떠 있으면
        함께 정리한다.
        """
        self._save_settings()
        if self._tray is not None:
            self._tray.hide()
        if self._help_window is not None:
            self._help_window.close()
        w = self._worker
        if w is not None:
            w.request_cancel()
            if self._worker_kind in _FILE_WRITING_KINDS:
                # 태그 쓰기 중 강제 종료하면 파일이 손상되므로 끝까지 기다린다.
                w.wait()
            elif not w.wait(10000):
                w.terminate()
                w.wait()
        super().closeEvent(event)