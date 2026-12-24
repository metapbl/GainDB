# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 META PUBLIC
"""파일 안전·오류 처리 테스트 (1.7.2 점검에서 나온 문제). 파일 작업은 tempfile 사본에서만."""

from __future__ import annotations

import os
import random
import shutil
import sys
import threading
import unittest
from pathlib import Path
from unittest import mock

from gaindb import writer
from gaindb.decode import _probe_stream_info
from gaindb.frame import parse_file
from gaindb.id3 import write_mp3gain_id3_tag
from gaindb.tag import read_mp3gain_tags
from tests._support import BaseGainTest

STEREO = "test_stereo_44k.mp3"


def _bytes(path) -> bytes:
    return Path(path).read_bytes()


class SafeWriteTest(BaseGainTest):
    def _names(self):
        return sorted(os.listdir(self._tmpdir))

    def test_failed_write_keeps_original_and_leaves_no_temp(self):
        path = self.copy_fixture(STEREO)
        before, names = _bytes(path), self._names()
        with mock.patch.object(writer.os, "fsync", side_effect=OSError("drive removed")):
            with self.assertRaises(OSError):
                writer.apply_gain(path, 1)
        self.assertEqual(_bytes(path), before)
        self.assertEqual(self._names(), names)

    def test_read_only_file_is_refused(self):
        path = self.copy_fixture(STEREO)
        before, names = _bytes(path), self._names()
        os.chmod(path, 0o444)
        self.addCleanup(lambda: os.path.exists(path) and os.chmod(path, 0o644))
        if os.access(path, os.W_OK):
            self.skipTest("running as root")
        with self.assertRaises(PermissionError):
            writer.apply_gain(path, 1)
        os.chmod(path, 0o644)
        self.assertEqual(_bytes(path), before)
        self.assertEqual(self._names(), names)

    @unittest.skipUnless(sys.platform == "win32", "Windows creation time")
    def test_creation_time_kept_on_windows(self):
        path = self.copy_fixture(STEREO)
        created = os.stat(path).st_birthtime_ns
        writer.apply_gain(path, 1)
        self.assertEqual(os.stat(path).st_birthtime_ns, created)

    @unittest.skipIf(sys.platform == "win32", "POSIX mode and symlinks")
    def test_mode_and_symlink_kept(self):
        path = self.copy_fixture(STEREO)
        os.chmod(path, 0o640)
        link = os.path.join(self._tmpdir, "link.mp3")
        os.symlink(path, link)
        before = _bytes(path)
        writer.apply_gain(link, 1)
        self.assertTrue(os.path.islink(link))
        self.assertEqual(os.stat(path).st_mode & 0o777, 0o640)
        self.assertNotEqual(_bytes(path), before)

    def test_id3_write_keeps_other_tmp_file(self):
        path = self.copy_fixture(STEREO)
        other = Path(path + ".TMP")
        other.write_text("user data")
        info, _ = read_mp3gain_tags(path, True)
        info.have_track_gain, info.track_gain = True, 1.0
        names = self._names()
        self.assertEqual(write_mp3gain_id3_tag(path, info), 1)
        self.assertEqual(other.read_text(), "user data")
        self.assertEqual(self._names(), names)


class FrameSyncTest(BaseGainTest):
    """재동기화 때 첫 프레임과 MPEG 버전·샘플레이트가 같은 헤더만 받는다(mp3gain 과 같음)."""

    # MPEG2 22.05 kHz 헤더. fixture 는 MPEG1 44.1 kHz.
    JUNK = (bytes([0xFF, 0xF3, 0x40, 0xC0]) + b"\x55" * 400) * 3

    def test_other_format_header_is_not_a_frame(self):
        clean = self.copy_fixture(STEREO)
        junk = os.path.join(self._tmpdir, "junk.mp3")
        Path(junk).write_bytes(_bytes(clean) + self.JUNK)
        self.assertEqual(writer.scan_gain(junk), writer.scan_gain(clean))
        self.assertEqual(len(list(parse_file(junk))), len(list(parse_file(clean))))
        writer.apply_gain(junk, 1)
        writer.apply_gain(clean, 1)
        self.assertEqual(_bytes(junk), _bytes(clean) + self.JUNK)

    def test_frames_after_junk_are_changed(self):
        path = self.copy_fixture(STEREO)
        data = _bytes(path)
        frames = list(parse_file(path))
        cut = frames[len(frames) // 2].offset
        Path(path).write_bytes(data[:cut] + self.JUNK + data[cut:])
        self.assertEqual(writer.apply_gain(path, 1), len(frames))
        self.assertEqual(_bytes(path)[cut:cut + len(self.JUNK)], self.JUNK)

    def test_junk_before_the_first_frame(self):
        """앞쪽 쓰레기(둘째 ID3v2 태그의 그림 등) 속 가짜 헤더를 첫 프레임으로 잡지 않는다(D148)."""
        clean = self.copy_fixture(STEREO)
        audio = _bytes(clean)
        writer.apply_gain(clean, 1)
        path = os.path.join(self._tmpdir, "front.mp3")
        for name, junk in [("other format", self.JUNK[:404])] + [
                (f"random {seed}", random.Random(seed).randbytes(60000)) for seed in range(5)]:
            with self.subTest(junk=name):
                Path(path).write_bytes(junk + audio)
                writer.apply_gain(path, 1)
                self.assertEqual(_bytes(path), junk + _bytes(clean))

    def test_single_frame_before_a_tag(self):
        """뒤에 이어지는 프레임이 없어도 프레임이 하나뿐인 파일은 읽는다."""
        path = self.copy_fixture(STEREO)
        frame = list(parse_file(path))[1]
        Path(path).write_bytes(_bytes(path)[frame.offset:frame.offset + frame.frame_len] + b"TAG" + bytes(125))
        self.assertEqual(len(list(parse_file(path))), 1)


class DecodeTest(BaseGainTest):
    def test_many_decoder_errors_do_not_hang(self):
        path = os.path.join(self._tmpdir, "damaged.mp3")
        rnd = random.Random(1)
        buf = bytearray(_bytes(self.copy_fixture(STEREO)) * 20)
        for k in range(5000, len(buf), 300):
            buf[k] = rnd.randrange(256)
        Path(path).write_bytes(buf)

        from gaindb.api import analyze_file
        from gaindb.decode import decode_pcm
        for func in (analyze_file, decode_pcm):
            with self.subTest(func=func.__name__):
                done = threading.Event()

                def run():
                    try:
                        func(path)
                    finally:
                        done.set()

                threading.Thread(target=run, daemon=True).start()
                self.assertTrue(done.wait(60), "decoder hung")

    def test_name_starting_with_dash(self):
        shutil.move(self.copy_fixture(STEREO), os.path.join(self._tmpdir, "-song.mp3"))
        cwd = os.getcwd()
        self.addCleanup(os.chdir, cwd)
        os.chdir(self._tmpdir)
        self.assertEqual(_probe_stream_info(Path("-song.mp3"))[0], 44100)


class CliKeepsGoingTest(BaseGainTest):
    """파일 하나가 실패해도 나머지를 처리하고 1로 끝난다."""

    def setUp(self) -> None:
        super().setUp()
        self.a = self.copy_fixture("test_gain_44k.mp3")
        self.b = self.copy_fixture(STEREO)
        self.missing = os.path.join(self._tmpdir, "missing.mp3")

    def _run(self, *args):
        r = self.run_cli(args)
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        return r

    def _undo(self, path):
        return read_mp3gain_tags(path)[0].undo_left

    def test_missing_file(self):
        for opts in (["-g", "1"], ["-u"], ["-r", "-c"], ["-s", "c"], ["-s", "d"], ["-a", "-c", "-d", "6"]):
            with self.subTest(opts=opts):
                r = self._run(*opts, self.a, self.missing, self.b)
                self.assertIn(self.missing, r.stderr)
                if opts[0] == "-g":
                    self.assertEqual((self._undo(self.a), self._undo(self.b)), (-1, -1))
                if opts == ["-u"]:
                    self.assertEqual((self._undo(self.a), self._undo(self.b)), (0, 0))

    def test_album_applies_to_the_rest(self):
        self._run("-a", "-c", "-d", "6", self.a, self.missing)
        self.assertNotEqual(self._undo(self.a), 0)

    def test_only_missing_file(self):
        self._run(self.missing)

    def test_single_channel_on_joint_stereo(self):
        before = _bytes(self.a)
        r = self._run("-l", "0", "1", self.a, self.b)
        self.assertIn(self.a, r.stderr)
        self.assertEqual(_bytes(self.a), before)
        self.assertEqual(self._undo(self.b), -1)


if __name__ == "__main__":
    unittest.main()
