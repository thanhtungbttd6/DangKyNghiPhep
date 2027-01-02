"""Mở dữ liệu thật hoặc dữ liệu mẫu. Hai sổ là hai file riêng nên không bao giờ lẫn vào nhau.

Dữ liệu mẫu luôn sát hôm nay: nếu người xem chưa sửa gì thì sang ngày mới tạo lại; đã thử nhập, sửa… thì giữ nguyên
và dời mọi ngày tháng theo số ngày đã trôi qua.
"""

from __future__ import annotations

from datetime import date, datetime

from dangkynghiphep import __version__
from dangkynghiphep.cau_hinh import duong_dan_csdl
from dangkynghiphep.du_lieu import du_lieu_mau
from dangkynghiphep.du_lieu.kho import Kho


def mo_so(loai: str, moi: bool = False, bay_gio: datetime | None = None) -> Kho:
    """``loai``: ``that`` | ``mau``. ``moi``: tạo lại dữ liệu mẫu từ đầu (không bao giờ áp dụng cho dữ liệu thật)."""
    duong_dan = duong_dan_csdl(loai)
    if loai == "that":
        return Kho(duong_dan)
    bay_gio = bay_gio or datetime.now()
    if duong_dan.exists() and not moi:
        kho = Kho(duong_dan)
        ngay_cu = kho.lay_thong_tin("mau_ngay")
        if kho.lay_thong_tin("mau_ban") != __version__:      # bản mới đổi cách dùng thì mẫu cũ không còn khớp
            ngay_cu = ""
        if ngay_cu == bay_gio.date().isoformat():
            return kho
        if ngay_cu and kho.lay_thong_tin("mau_dau") != _dau_vet(kho):
            _doi_ngay(kho, (bay_gio.date() - date.fromisoformat(ngay_cu)).days)
            kho.dat_thong_tin(mau_ngay=bay_gio.date().isoformat())
            return kho
        kho.dong()
    for duoi in ("", "-wal", "-shm"):
        duong_dan.with_name(duong_dan.name + duoi).unlink(missing_ok=True)
    kho = Kho(duong_dan)
    du_lieu_mau.nap(kho, bay_gio)
    kho.dat_thong_tin(mau_ngay=bay_gio.date().isoformat(), mau_dau=_dau_vet(kho), mau_ban=__version__)
    return kho


def _dau_vet(kho: Kho) -> str:
    """Dấu vết để biết người xem đã thay đổi dữ liệu mẫu chưa."""
    return str(kho._ds("SELECT (SELECT COUNT(*) FROM dien_bien) AS viec, (SELECT GROUP_CONCAT(ho_ten || cap_bac || chuc_vu"
                       " || don_vi_id || dang_cong_tac) FROM quan_nhan) AS nguoi,"
                       " (SELECT GROUP_CONCAT(ten) FROM don_vi) AS don_vi")[0])


def _doi_ngay(kho: Kho, so: int) -> None:
    lui = f"{so:+d} days"
    with kho.giao_dich() as kn:
        kn.execute("UPDATE don_nghi SET tu_ngay = date(tu_ngay, ?), den_ngay = date(den_ngay, ?),"
                   " di_luc = strftime('%Y-%m-%dT%H:%M:%S', di_luc, ?), ve_luc = strftime('%Y-%m-%dT%H:%M:%S', ve_luc, ?)",
                   (lui,) * 4)
        kn.execute("UPDATE dien_bien SET luc = strftime('%Y-%m-%dT%H:%M:%S', luc, ?)", (lui,))
