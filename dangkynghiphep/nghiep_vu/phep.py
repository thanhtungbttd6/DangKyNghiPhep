"""Quy tắc nghỉ: số ngày phép năm, các bước duyệt, số ngày đã dùng.

Số ngày theo Điều 6, 7 Thông tư 56/2025/TT-BQP (hiệu lực 01/7/2025): dưới 15 năm 20 ngày, từ 15 năm 25 ngày, từ 25 năm
30 ngày; đóng quân xa cộng 5 hoặc 10 ngày; phép đặc biệt mỗi lần không quá 10 ngày; thời gian đi đường không tính vào
phép. Các con số nằm trong ``CaiDat`` để đơn vị chỉnh được khi quy định thay đổi.
"""

from __future__ import annotations

from dataclasses import dataclass, fields
from datetime import date

from dangkynghiphep.nghiep_vu import danh_muc
from dangkynghiphep.nghiep_vu.thoi_gian import dem_ngay, ngay, so_nam


@dataclass
class CaiDat:
    """Cài đặt của đơn vị. Tên trường cũng là khoá lưu trong bảng ``thong_tin``."""

    ten_don_vi: str = "Tiểu đoàn"
    cap_tren: str = ""
    dia_danh: str = ""
    cap: str = "tieu_doan"              # tieu_doan | dai_doi: cấp đang dùng phần mềm
    cap_tren_duyet: str = "phep"        # phep | tat_ca | khong: loại nghỉ còn phải chờ cấp trên phê duyệt
    chuc_vu_ky: str = "Tiểu đoàn trưởng"
    nguoi_ky: str = ""
    ngay_duoi_15: int = 20
    ngay_tu_15: int = 25
    ngay_tu_25: int = 30
    dac_biet_toi_da: int = 10
    tranh_thu_toi_da: int = 3
    tranh_thu_moi_thang: int = 2
    vang_toi_da: int = 25               # phần trăm quân số vắng, vượt thì nhắc
    bo_cuoi_tuan: int = 0               # 1: không tính Thứ Bảy, Chủ nhật vào ngày phép

    @classmethod
    def tu(cls, thong_tin: dict[str, str]) -> CaiDat:
        gia_tri = {}
        for f in fields(cls):
            if f.name in thong_tin:
                gia_tri[f.name] = int(thong_tin[f.name]) if isinstance(f.default, int) else thong_tin[f.name]
        return cls(**gia_tri)


def tieu_chuan(nhap_ngu: str, cong_them: int, nam: int, cd: CaiDat) -> int:
    """Số ngày phép cả năm, tính theo số năm công tác đạt được trong năm đó."""
    so = so_nam(nhap_ngu, date(nam, 12, 31))
    goc = cd.ngay_tu_25 if so >= 25 else cd.ngay_tu_15 if so >= 15 else cd.ngay_duoi_15
    return goc + cong_them


def so_ngay_nghi(loai: str, tu: date, den: date, ngay_duong: int, cd: CaiDat) -> int:
    """Số ngày nghỉ tính cho đơn. Ngày đi đường không tính vào phép."""
    bo = bool(cd.bo_cuoi_tuan) and loai == "phep"
    return max(0, dem_ngay(tu, den, bo) - (ngay_duong if loai != "tranh_thu" else 0))


def so_ngay_thuc(don: dict, cd: CaiDat) -> int:
    """Về sớm thì chỉ tính đến ngày về; còn lại tính như đã duyệt."""
    if don["trang_thai"] == "da_ve" and don["ve_luc"] and ngay(don["ve_luc"]) < ngay(don["den_ngay"]):
        ve = max(ngay(don["ve_luc"]), ngay(don["tu_ngay"]))
        return max(0, min(don["so_ngay"], so_ngay_nghi(don["loai"], ngay(don["tu_ngay"]), ve, don["ngay_duong"], cd)))
    return don["so_ngay"]


def can_cap_tren(loai: str, cd: CaiDat) -> bool:
    return cd.cap_tren_duyet == "tat_ca" or (cd.cap_tren_duyet == "phep" and loai != "tranh_thu")


def cac_buoc(loai: str, qua_dai_doi: bool, cd: CaiDat) -> list[str]:
    """Đường đi của đơn: các bước chờ duyệt rồi ``da_duyet``. ``qua_dai_doi``: người đăng ký thuộc đại đội."""
    buoc = ["cho_don_vi"] if qua_dai_doi and cd.cap == "tieu_doan" else []
    buoc.append("cho_chi_huy")
    if can_cap_tren(loai, cd):
        buoc.append("cho_cap_tren")
    return buoc + ["da_duyet"]


def buoc_sau(trang_thai: str, loai: str, qua_dai_doi: bool, cd: CaiDat) -> str:
    """Trạng thái sau khi đồng ý. Cài đặt có thể đã đổi sau lúc đăng ký nên chỉ xét thứ tự các bước còn lại."""
    thu_tu = list(danh_muc.CHO_DUYET) + ["da_duyet"]
    con_lai = [b for b in cac_buoc(loai, qua_dai_doi, cd) if thu_tu.index(b) > thu_tu.index(trang_thai)]
    return con_lai[0]


def vang_ngay(don: dict, d: date) -> bool:
    """Đơn đã duyệt có làm người này vắng vào ngày ``d`` không. Đã về thì ngày về tính là có mặt."""
    if don["trang_thai"] not in danh_muc.DUOC_NGHI or ngay(don["tu_ngay"]) > d:
        return False
    if don["trang_thai"] == "da_ve" and don["ve_luc"]:
        return d < ngay(don["ve_luc"])
    return d <= ngay(don["den_ngay"])


def qua_han(don: dict, bay_gio) -> bool:
    return don["trang_thai"] == "dang_nghi" and f"{don['den_ngay']}T{don['gio_ve']}" < bay_gio.isoformat()
