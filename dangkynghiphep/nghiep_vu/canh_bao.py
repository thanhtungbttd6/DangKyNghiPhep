"""Cảnh báo cho người quản lý: ai hết hạn nghỉ, đơn vị nào sắp vắng đông, ai còn phép khi sắp hết năm. Lời viết cho cán bộ đọc."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta

from dangkynghiphep.nghiep_vu import danh_muc
from dangkynghiphep.nghiep_vu.phep import CaiDat, qua_han, tieu_chuan, vang_ngay
from dangkynghiphep.nghiep_vu.thoi_gian import cach_hom_nay, ngay, viet
from dangkynghiphep.nghiep_vu.thong_ke import da_dung

QUAN_SO_TRUOC = 14      # nhìn trước bao nhiêu ngày để nhắc đơn vị sắp vắng đông
SAP_DI_TRUOC = 3

# loại: (tên nhóm, tông màu, biểu tượng), xếp theo mức gấp
NHOM = {
    "qua_han": ("Quá hạn chưa về", "do", "circle-alert"),
    "sap_ve": ("Sắp hết hạn nghỉ", "ho_phach", "clock"),
    "don_cu": ("Chưa duyệt từ bản trước", "ho_phach", "hourglass"),
    "quan_so": ("Đơn vị sắp vắng đông", "ho_phach", "users"),
    "phep_nam": ("Còn phép, sắp hết năm", "ho_phach", "calendar-clock"),
    "sap_di": ("Sắp đi nghỉ", "lam", "luggage"),
}


@dataclass
class CanhBao:
    loai: str
    ten: str
    chu: str
    khoa: str                       # để mỗi việc chỉ thông báo một lần
    don: dict | None = None
    quan_nhan_id: int | None = None


def lap(quan_nhan: list[dict], cac_don: list[dict], don_vi: list[dict], cd: CaiDat, bay_gio: datetime) -> list[CanhBao]:
    """``cac_don``: các đơn còn hiệu lực. Kết quả xếp theo thứ tự nhóm trong ``NHOM``, trong nhóm việc gấp trước."""
    hom_nay = bay_gio.date()
    kq: list[CanhBao] = []
    for d in sorted(cac_don, key=lambda d: (d["den_ngay"], d["gio_ve"])):
        con = (ngay(d["den_ngay"]) - hom_nay).days
        if qua_han(d, bay_gio):
            tre = f"quá {-con} ngày" if con < 0 else "quá giờ hẹn"
            kq.append(CanhBao("qua_han", d["ho_ten"], f"{d['don_vi']}. Hẹn về {d['gio_ve']} {viet(d['den_ngay'])}, {tre}", f"qua_han{d['id']}", d))
        elif d["trang_thai"] == "dang_nghi" and con <= cd.nhac_ve_truoc:
            kq.append(CanhBao("sap_ve", d["ho_ten"], f"{d['don_vi']}. Hết hạn {cach_hom_nay(d['den_ngay'], hom_nay)}, {d['gio_ve']}",
                              f"sap_ve{d['id']}", d))
        elif d["trang_thai"] in danh_muc.CHO_DUYET:
            kq.append(CanhBao("don_cu", d["ho_ten"], f"{d['don_vi']}. Bấm vào để duyệt hoặc huỷ", f"don_cu{d['id']}", d))
        elif d["trang_thai"] == "da_duyet" and (ngay(d["tu_ngay"]) - hom_nay).days <= SAP_DI_TRUOC:
            kq.append(CanhBao("sap_di", d["ho_ten"], f"{d['don_vi']}. Đi {cach_hom_nay(d['tu_ngay'], hom_nay)}, {d['gio_di']}",
                              f"sap_di{d['id']}", d))
    kq += _quan_so(quan_nhan, cac_don, don_vi, cd, hom_nay)
    kq += _phep_nam(quan_nhan, cac_don, cd, hom_nay)
    return sorted(kq, key=lambda c: list(NHOM).index(c.loai))


def _quan_so(quan_nhan: list[dict], cac_don: list[dict], don_vi: list[dict], cd: CaiDat, hom_nay: date) -> list[CanhBao]:
    """Mỗi đơn vị tối đa một dòng: ngày vắng đông nhất, hoặc ngày không còn chỉ huy nào ở lại."""
    kq = []
    for v in don_vi:
        nguoi = {q["id"] for q in quan_nhan if q["don_vi_id"] == v["id"]}
        chi_huy = {q["id"] for q in quan_nhan if q["id"] in nguoi and danh_muc.la_chi_huy(q["chuc_vu"])}
        vang = {}
        for i in range(QUAN_SO_TRUOC):
            n = hom_nay + timedelta(i)
            vang[n] = {d["quan_nhan_id"] for d in cac_don if d["quan_nhan_id"] in nguoi and vang_ngay(d, n)}
        dong = max(vang, key=lambda n: len(vang[n]))
        thieu = next((n for n in vang if len(chi_huy) > 1 and chi_huy <= vang[n]), None)
        y = []
        if thieu:
            y.append(f"Ngày {viet(thieu, False)} không còn chỉ huy nào ở lại")
        if len(vang[dong]) > max(1, len(nguoi) * cd.vang_toi_da / 100):
            y.append(f"Ngày {viet(dong, False)} vắng {len(vang[dong])} trên {len(nguoi)} đồng chí")
        if y:
            kq.append(CanhBao("quan_so", v["ten"], ". ".join(y), f"quan_so{v['id']}-{thieu or dong}"))
    return kq


def _phep_nam(quan_nhan: list[dict], cac_don: list[dict], cd: CaiDat, hom_nay: date) -> list[CanhBao]:
    if hom_nay.month < cd.nhac_phep_tu_thang:
        return []
    nam, con_lai = hom_nay.year, (date(hom_nay.year, 12, 31) - hom_nay).days + 1
    kq = []
    for q in quan_nhan:
        con = tieu_chuan(q["nhap_ngu"], q["cong_them"], nam, cd) - da_dung(q["id"], nam, cac_don, cd, True)
        if con > 0:
            chu = f"{q['don_vi']}. Còn {con} ngày phép" + (f", năm nay chỉ còn {con_lai} ngày" if con > con_lai else "")
            kq.append((con, CanhBao("phep_nam", q["ho_ten"], chu, f"phep_nam{q['id']}-{nam}", quan_nhan_id=q["id"])))
    return [c for _, c in sorted(kq, key=lambda x: -x[0])]


def so_gap(ds: list[CanhBao]) -> int:
    """Số hiện cạnh mục Cảnh báo: những đồng chí quá hạn hoặc sắp hết hạn nghỉ."""
    return sum(c.loai in ("qua_han", "sap_ve") for c in ds)


def tom_tat(ds: list[CanhBao]) -> str:
    """Một câu cho thông báo lúc mở phần mềm; rỗng nếu không có gì gấp."""
    dem = lambda loai: sum(c.loai == loai for c in ds)  # noqa: E731
    y = [f"{so} {chu}" for so, chu in ((dem("qua_han"), "đồng chí quá hạn chưa về"), (dem("sap_ve"), "đồng chí sắp hết hạn nghỉ"),
                                      (dem("quan_so"), "đơn vị sắp vắng đông"), (dem("phep_nam"), "đồng chí còn phép năm nay")) if so]
    return ", ".join(y)
