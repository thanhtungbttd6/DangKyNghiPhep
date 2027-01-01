"""Sao lưu toàn bộ sổ ra một file và khôi phục lại. Dùng được cả khi sổ đang mở."""

from __future__ import annotations

import shutil
import sqlite3
import tempfile
from datetime import datetime
from pathlib import Path

from dangkynghiphep.cau_hinh import thu_muc_con
from dangkynghiphep.du_lieu import csdl

_BANG_CAN = {"thong_tin", "don_vi", "quan_nhan", "don_nghi", "dien_bien"}


def ten_goi_y() -> str:
    return f"so-nghi-phep-{datetime.now():%Y-%m-%d-%H%M}.db"


def sao_luu(kho, duong_dan: Path | str) -> Path:
    """Ghi xong mới đổi tên, nên mất điện giữa chừng không để lại bản hỏng."""
    dich = Path(duong_dan)
    if dich.resolve() == kho.duong_dan.resolve():
        raise ValueError("Hãy chọn tên khác, đây là sổ đang dùng.")
    tam = dich.with_name(dich.name + ".tam")
    tam.unlink(missing_ok=True)
    kn = sqlite3.connect(str(tam))
    try:
        kho._kn.backup(kn)
        kn.execute("PRAGMA journal_mode = DELETE")
    finally:
        kn.close()
    tam.replace(dich)
    kho.dat_thong_tin(sao_luu_luc=datetime.now().isoformat(timespec="seconds"))
    return dich


def khoi_phuc(kho, duong_dan: Path | str) -> Path:
    """Thay sổ đang dùng bằng bản sao lưu. Sổ cũ được cất lại trước, trả đường dẫn bản cất."""
    with tempfile.TemporaryDirectory() as tm:
        ban = Path(tm) / "ban-sao.db"
        shutil.copyfile(duong_dan, ban)
        kn = sqlite3.connect(str(ban))
        try:
            _kiem_tra(kn, kho.la_mau)
            cu = sao_luu(kho, thu_muc_con("sao-luu") / f"truoc-khi-khoi-phuc-{datetime.now():%Y-%m-%d-%H%M%S}.db")
            kn.backup(kho._kn)
        finally:
            kn.close()
    csdl.chuan_bi(kho._kn)
    kho.nap_cai_dat()
    return cu


def _kiem_tra(kn: sqlite3.Connection, dang_mo_mau: bool) -> None:
    la = "File này không phải bản sao lưu của Sổ nghỉ phép."
    try:
        bang = {d[0] for d in kn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        if not _BANG_CAN <= bang:
            raise ValueError(la)
        if kn.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise ValueError("Bản sao lưu bị hỏng, không dùng được.")
        tt = dict(kn.execute("SELECT khoa, gia_tri FROM thong_tin"))
    except sqlite3.DatabaseError:
        raise ValueError(la) from None
    if int(tt.get("phien_ban_luoc_do", 0)) > csdl.PHIEN_BAN_LUOC_DO:
        raise ValueError("Bản sao lưu này của phần mềm mới hơn. Hãy cập nhật phần mềm trước.")
    if bool(tt.get("mau_ngay")) != dang_mo_mau:
        raise ValueError("Không trộn dữ liệu mẫu với dữ liệu thật. Hãy chuyển đúng sổ rồi khôi phục.")
