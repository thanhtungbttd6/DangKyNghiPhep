"""Tên phần mềm, đường dẫn dữ liệu và tài nguyên.

Dữ liệu nằm trong thư mục ``du-lieu`` tại gốc dự án (không đưa lên git).
Biến môi trường ``NGHIPHEP_THU_MUC_DU_LIEU`` đổi sang thư mục khác (dùng khi kiểm thử).
"""

from __future__ import annotations

import os
from pathlib import Path

TEN_PHAN_MEM = "Sổ nghỉ phép"
TEN_DAY_DU = "Phần mềm đăng ký, quản lý nghỉ phép và nghỉ tranh thủ"

_GOI = Path(__file__).resolve().parent

# Hai sổ là hai file riêng: dữ liệu thật của đơn vị và dữ liệu mẫu (tên giả) để xem thử
FILE_SO = {"that": "so-nghi-phep.db", "mau": "so-mau.db"}


def thu_muc_tai_nguyen() -> Path:
    return _GOI / "tai_nguyen"


def thu_muc_du_lieu() -> Path:
    thu_muc = Path(os.environ.get("NGHIPHEP_THU_MUC_DU_LIEU") or _GOI.parent / "du-lieu")
    thu_muc.mkdir(parents=True, exist_ok=True)
    return thu_muc


def duong_dan_csdl(loai: str = "that") -> Path:
    return thu_muc_du_lieu() / FILE_SO[loai]


def so_dang_dung() -> str:
    """Sổ mở lần trước. Lần đầu chạy mở dữ liệu mẫu để xem thử."""
    try:
        loai = (thu_muc_du_lieu() / "so-dang-dung.txt").read_text(encoding="utf-8").strip()
    except (OSError, UnicodeDecodeError):
        loai = ""
    return loai if loai in FILE_SO else "mau"


def ghi_so_dang_dung(loai: str) -> None:
    (thu_muc_du_lieu() / "so-dang-dung.txt").write_text(loai, encoding="utf-8")


def thu_muc_con(ten: str) -> Path:
    """``giay-to`` (giấy nghỉ, thẻ, báo cáo) hoặc ``sao-luu`` trong thư mục dữ liệu."""
    thu_muc = thu_muc_du_lieu() / ten
    thu_muc.mkdir(parents=True, exist_ok=True)
    return thu_muc
