"""Ngày tháng: đọc, viết kiểu Việt Nam, đếm ngày nghỉ."""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta

THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"]


def ngay(chu: str | date) -> date:
    return chu if isinstance(chu, date) else date.fromisoformat(chu[:10])


def viet(d: str | date, nam: bool = True) -> str:
    d = ngay(d)
    return f"{d:%d/%m/%Y}" if nam else f"{d:%d/%m}"


def viet_thu(d: str | date, nam: bool = True) -> str:
    d = ngay(d)
    return f"{THU[d.weekday()]}, {viet(d, nam)}"


def khoang(tu: str | date, den: str | date) -> str:
    """``02/01 – 05/01/2027``."""
    tu, den = ngay(tu), ngay(den)
    return viet(den) if tu == den else f"{viet(tu, tu.year != den.year)} – {viet(den)}"


def viet_luc(luc: str) -> str:
    return f"{datetime.fromisoformat(luc):%H:%M %d/%m/%Y}"


def cac_ngay(tu: date, den: date) -> list[date]:
    return [tu + timedelta(i) for i in range((den - tu).days + 1)]


def dem_ngay(tu: date, den: date, bo_cuoi_tuan: bool = False) -> int:
    return sum(1 for d in cac_ngay(tu, den) if not (bo_cuoi_tuan and d.weekday() >= 5))


def cach_hom_nay(d: str | date, hom_nay: date) -> str:
    so = (ngay(d) - hom_nay).days
    return {0: "hôm nay", 1: "ngày mai", -1: "hôm qua"}.get(so, f"sau {so} ngày" if so > 0 else f"{-so} ngày trước")


def doc_thang(chu: object) -> str:
    """Tháng nhập ngũ: ``9/2015``, ``09-2015``, ``2015``, ngày Excel → ``2015-09``. Không đọc được thì báo lỗi."""
    if isinstance(chu, (date, datetime)):
        return f"{chu:%Y-%m}"
    chu = str(chu or "").strip()
    if not chu:
        return ""
    so = [int(x) for x in re.findall(r"\d+", chu)]
    if len(so) == 1:
        thang, nam = 1, so[0]
    elif len(so) >= 2 and so[0] > 1900:
        nam, thang = so[:2]
    elif len(so) >= 2:
        thang, nam = so[-2:]
    else:
        thang = nam = 0
    if not (1 <= thang <= 12 and 1950 <= nam <= 2100):
        raise ValueError(f"Tháng nhập ngũ “{chu}” chưa đúng. Hãy ghi dạng 09/2015.")
    return f"{nam}-{thang:02d}"


def so_nam(nhap_ngu: str, den: date) -> int:
    """Số năm công tác tròn tính đến ``den``."""
    if not nhap_ngu:
        return 0
    nam, thang = (int(x) for x in nhap_ngu.split("-"))
    return max(0, den.year - nam - (den.month < thang))
