"""Âm thanh hiệu ứng: ``phat("thanh_cong")``. Phát không chặn giao diện.

Windows dùng ``winsound`` (thư viện chuẩn, không cần cài thêm). Máy khác: im lặng.
Bật / tắt lưu ở ``thong_tin.am_thanh`` (nút loa cuối thanh điều hướng). Biến môi trường ``NGHIPHEP_TAT_AM_THANH=1``
tắt hẳn (kiểm thử, chụp giao diện).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from dangkynghiphep.cau_hinh import thu_muc_tai_nguyen

DANH_SACH = ("chao", "thanh_cong", "thong_tin", "canh_bao", "loi", "xoa", "mo")
_bat = True


def dat_bat(bat: bool) -> None:
    global _bat
    _bat = bat


def dang_bat() -> bool:
    return _bat and not os.environ.get("NGHIPHEP_TAT_AM_THANH")


def phat(ten: str) -> None:
    if ten in DANH_SACH:
        _phat_tep(thu_muc_tai_nguyen() / "am_thanh" / f"{ten}.wav")


def _phat_tep(tep: Path) -> None:
    if not dang_bat() or sys.platform != "win32":
        return
    try:
        import winsound
        winsound.PlaySound(str(tep),
                           winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
    except (ImportError, RuntimeError, OSError):
        pass
