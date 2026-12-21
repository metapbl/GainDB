# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 META PUBLIC
"""깨진 APE 머리 처리 (D127).

AIMP 고급 태그 편집기는 APE를 지울 때 꼬리 Length만큼만 잘라 내어
[오디오][APE 머리 32바이트]를 남긴다. 여기에 게인을 쓰면 원본 mp3gain은
끝 오디오를 덮고 깨진 머리를 남긴다. GaindB는 남은 머리 32바이트만 잘라 내고,
ID가 APETAGEX가 아닌 머리는 새로 만든다.

fixture 불간섭: 모든 작업은 tempfile 사본에서만(BaseGainTest).
"""

from __future__ import annotations

from gaindb.tag import (
    _ape_field,
    _make_ape_footer,
    _read_le32,
    read_mp3gain_ape_tag,
    write_mp3gain_ape_tag,
)
from tests._support import BaseGainTest

FILLER = b"\x55" * 12  # AIMP가 남긴 채움 바이트 자리


def _write_gain(path: str) -> None:
    info, file_tags = read_mp3gain_ape_tag(path)
    info.have_track_gain = True
    info.track_gain = 1.0
    write_mp3gain_ape_tag(path, info, file_tags)


class ApeBrokenHeaderTest(BaseGainTest):
    FIXTURE = "test_gain_44k.mp3"

    def _prepare(self, tail: bytes) -> tuple[str, bytes]:
        path = self.copy_fixture(self.FIXTURE)
        with open(path, "rb") as f:
            audio = f.read()
        with open(path, "ab") as f:
            f.write(tail)
        return path, audio

    def _assert_clean_tag(self, path: str, audio: bytes) -> bytes:
        with open(path, "rb") as f:
            data = f.read()
        self.assertEqual(data[: len(audio)], audio, "오디오 바이트가 바뀜")
        header = data[len(audio) : len(audio) + 32]
        self.assertEqual(header[0:8], b"APETAGEX")
        self.assertEqual(_read_le32(header, 8), 2000)
        self.assertEqual(header[24:32], b"\x00" * 8)
        # 태그는 하나뿐: 머리 Length(꼬리+본문) + 머리 32 = 파일 끝까지.
        self.assertEqual(len(audio) + 32 + _read_le32(header, 12), len(data))
        return data[len(audio) :]

    def test_lone_header_is_stripped(self):
        body = _ape_field("ARTIST", "x" * 100)
        tag_len = 64 + len(body)
        path, audio = self._prepare(_make_ape_footer(True, tag_len, 1, None))
        _write_gain(path)
        tag = self._assert_clean_tag(path, audio)
        self.assertIn(b"REPLAYGAIN_TRACK_GAIN", tag)
        self.assertNotIn(b"ARTIST", tag)

    def test_broken_header_id_is_rebuilt(self):
        body = _ape_field("ARTIST", "x" * 100)
        tag_len = 64 + len(body)
        header = bytearray(_make_ape_footer(True, tag_len, 1, None))
        header[0:12] = FILLER
        header[24:32] = FILLER[:8]
        tail = bytes(header) + body + _make_ape_footer(False, tag_len, 1, None)
        path, audio = self._prepare(tail)
        _write_gain(path)
        tag = self._assert_clean_tag(path, audio)
        self.assertIn(b"ARTIST", tag)  # 다른 필드는 보존
        self.assertIn(b"REPLAYGAIN_TRACK_GAIN", tag)
