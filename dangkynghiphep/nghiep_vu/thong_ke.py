"""Mọi phép cộng của màn Thống kê và báo cáo. Nhận danh sách đơn, quân nhân; không đọc sổ."""

from __future__ import annotations

from datetime import date, timedelta

from dangkynghiphep.nghiep_vu import danh_muc
from dangkynghiphep.nghiep_vu.phep import CaiDat, so_ngay_thuc, tieu_chuan
from dangkynghiphep.nghiep_vu.thoi_gian import ngay

KY = {"thang": "Tháng này", "quy": "Quý này", "nam": "Năm nay", "nam_truoc": "Năm trước", "12_thang": "12 tháng qua"}


def _cuoi_thang(nam: int, thang: int) -> date:
    return (date(nam + thang // 12, thang % 12 + 1, 1)) - timedelta(1)


def khoang_ky(ky: str, hom_nay: date) -> tuple[date, date]:
    nam, thang = hom_nay.year, hom_nay.month
    if ky == "thang":
        return date(nam, thang, 1), _cuoi_thang(nam, thang)
    if ky == "quy":
        dau = (thang - 1) // 3 * 3 + 1
        return date(nam, dau, 1), _cuoi_thang(nam, dau + 2)
    if ky == "nam":
        return date(nam, 1, 1), date(nam, 12, 31)
    if ky == "nam_truoc":
        return date(nam - 1, 1, 1), date(nam - 1, 12, 31)
    dau = nam * 12 + thang - 12
    return date(dau // 12, dau % 12 + 1, 1), _cuoi_thang(nam, thang)


def cac_thang(tu: date, den: date) -> list[str]:
    ds, i = [], tu.year * 12 + tu.month - 1
    while i <= den.year * 12 + den.month - 1:
        ds.append(f"{i // 12}-{i % 12 + 1:02d}")
        i += 1
    return ds


def da_dung(quan_nhan_id: int, nam: int, cac_don: list[dict], cd: CaiDat, ca_dang_cho: bool = False) -> int:
    """Số ngày phép năm đã dùng (đơn được duyệt). ``ca_dang_cho``: cộng cả đơn đang chờ duyệt."""
    nhom = danh_muc.CON_HIEU_LUC if ca_dang_cho else danh_muc.DUOC_NGHI
    return sum(so_ngay_thuc(d, cd) for d in cac_don if d["quan_nhan_id"] == quan_nhan_id and d["loai"] == "phep"
               and d["trang_thai"] in nhom and ngay(d["tu_ngay"]).year == nam)


def gop(quan_nhan: list[dict], cac_don: list[dict], don_vi: list[dict], tu: date, den: date, cd: CaiDat,
        hom_nay: date) -> dict:
    """Số liệu một kỳ. Đơn tính vào kỳ theo ngày đi. ``quan_nhan``, ``don_vi`` đã lọc theo phạm vi cần xem."""
    ids = {q["id"] for q in quan_nhan}
    don = [d for d in cac_don if d["quan_nhan_id"] in ids and d["trang_thai"] in danh_muc.DUOC_NGHI
           and tu <= ngay(d["tu_ngay"]) <= den]
    la_tt = lambda d: d["loai"] == "tranh_thu"  # noqa: E731
    thang = {t: [0, 0] for t in cac_thang(tu, den)}
    for d in don:
        thang[d["tu_ngay"][:7]][la_tt(d)] += 1
    nam = min(den, max(hom_nay, tu)).year
    nguoi = []
    for q in quan_nhan:
        rieng = [d for d in don if d["quan_nhan_id"] == q["id"]]
        tc, dung = tieu_chuan(q["nhap_ngu"], q["cong_them"], nam, cd), da_dung(q["id"], nam, cac_don, cd)
        nguoi.append({
            **q, "tieu_chuan": tc, "da_dung": dung, "con": tc - dung,
            "lan_phep": sum(not la_tt(d) for d in rieng), "lan_tranh_thu": sum(map(la_tt, rieng)),
            "ngay_phep": sum(so_ngay_thuc(d, cd) for d in rieng if not la_tt(d)),
            "ngay_tranh_thu": sum(so_ngay_thuc(d, cd) for d in rieng if la_tt(d)),
            "gan_nhat": max((d["tu_ngay"] for d in rieng), default=""),
        })
    nguoi.sort(key=lambda n: (n["da_dung"] / (n["tieu_chuan"] or 1), n["lan_phep"] + n["lan_tranh_thu"]))
    theo_dv = []
    for dv in don_vi:
        trong = [n for n in nguoi if n["don_vi_id"] == dv["id"]]
        if trong:
            theo_dv.append({"ten": dv["ten"], "quan_so": len(trong), "da_dung": sum(n["da_dung"] for n in trong),
                            "tieu_chuan": sum(n["tieu_chuan"] for n in trong),
                            "lan_phep": sum(n["lan_phep"] for n in trong),
                            "lan_tranh_thu": sum(n["lan_tranh_thu"] for n in trong)})
    return {
        "tu": tu, "den": den, "nam": nam, "quan_so": len(quan_nhan),
        "lan_phep": sum(not la_tt(d) for d in don), "lan_tranh_thu": sum(map(la_tt, don)),
        "da_dung": sum(n["da_dung"] for n in nguoi), "tieu_chuan": sum(n["tieu_chuan"] for n in nguoi),
        "chua_phep": [n for n in nguoi if not n["da_dung"]], "nguoi": nguoi, "don_vi": theo_dv,
        "thang": [(t, *v) for t, v in thang.items()],
        "ve_muon": sum(1 for d in don if d["ve_luc"] and d["ve_luc"][:16] > f"{d['den_ngay']}T{d['gio_ve']}"),
    }


def nhan_dinh(s: dict) -> str:
    """Một câu tóm tắt cho người đọc lướt."""
    if not s["quan_so"]:
        return "Chưa có quân nhân nào trong danh sách."
    if not s["lan_phep"] + s["lan_tranh_thu"]:
        return "Chưa có lượt nghỉ nào trong thời gian này."
    chua = len(s["chua_phep"])
    dau = f"Có {s['lan_phep']} lượt nghỉ phép và {s['lan_tranh_thu']} lượt tranh thủ."
    return dau + (f" Năm {s['nam']} còn {chua} đồng chí chưa nghỉ phép." if chua
                  else f" Năm {s['nam']} mọi đồng chí đều đã nghỉ phép.")
