"""Xem trước đơn nghỉ: điều gì không được, điều gì cần để ý, điều gì ổn. Lời viết cho cán bộ đọc."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from dangkynghiphep.nghiep_vu import danh_muc
from dangkynghiphep.nghiep_vu.phep import CaiDat, so_ngay_nghi, vang_ngay
from dangkynghiphep.nghiep_vu.thoi_gian import cac_ngay, khoang, ngay, viet

CHAN, NHAC, TOT = "chan", "nhac", "tot"


@dataclass
class NhanXet:
    muc: str            # chan: không gửi được; nhac: vẫn gửi được nhưng cần cân nhắc; tot: ổn
    chu: str


def xem_don(don: dict, quan_nhan: dict, cac_don: list[dict], dong_doi: list[dict], con_phep: int, cd: CaiDat,
            hom_nay: date) -> list[NhanXet]:
    """``don``: loai, tu_ngay, den_ngay (date), ngay_duong, id (nếu đã có). ``con_phep``: số ngày phép còn lại, chưa trừ
    đơn này. ``cac_don``: các đơn còn hiệu lực của cả đơn vị. ``dong_doi``: quân nhân đang công tác."""
    tu, den, loai = ngay(don["tu_ngay"]), ngay(don["den_ngay"]), don["loai"]
    if den < tu:
        return [NhanXet(CHAN, "Ngày về đang trước ngày đi.")]
    if (den - tu).days > 120:
        return [NhanXet(CHAN, "Thời gian nghỉ quá dài. Hãy xem lại ngày về.")]
    kq: list[NhanXet] = []
    so = so_ngay_nghi(loai, tu, den, don.get("ngay_duong", 0), cd)
    khac = [d for d in cac_don if d["id"] != don.get("id")]

    for d in khac:
        dau, cuoi = ngay(d["tu_ngay"]), ngay(d["den_ngay"])
        if d["trang_thai"] == "da_ve" and d["ve_luc"]:
            cuoi = ngay(d["ve_luc"]) - timedelta(ngay(d["ve_luc"]) > dau)       # đã về thì đi lại ngay hôm về được
        if d["quan_nhan_id"] == quan_nhan["id"] and dau <= den and cuoi >= tu:
            kq.append(NhanXet(CHAN, f"Đồng chí đã có đợt {danh_muc.LOAI_NGHI[d['loai']].lower()} "
                                    f"{khoang(d['tu_ngay'], d['den_ngay'])} trùng ngày."))
            break
    if loai == "phep":
        if so > con_phep:
            kq.append(NhanXet(CHAN, f"Xin nghỉ {so} ngày nhưng chỉ còn {max(0, con_phep)} ngày phép trong năm {tu.year}."))
        else:
            kq.append(NhanXet(TOT, f"Nghỉ {so} ngày phép, sau đợt này còn {con_phep - so} ngày."))
    elif loai == "dac_biet":
        kq.append(NhanXet(CHAN, f"Phép đặc biệt mỗi lần không quá {cd.dac_biet_toi_da} ngày.") if so > cd.dac_biet_toi_da
                  else NhanXet(TOT, f"Nghỉ {so} ngày, không trừ vào phép năm."))
    else:
        if so > cd.tranh_thu_toi_da:
            kq.append(NhanXet(NHAC, f"Tranh thủ {so} ngày, dài hơn mức thường duyệt ({cd.tranh_thu_toi_da} ngày)."))
        thang = [d for d in khac if d["quan_nhan_id"] == quan_nhan["id"] and d["loai"] == "tranh_thu"
                 and str(d["tu_ngay"])[:7] == tu.isoformat()[:7]]
        if len(thang) >= cd.tranh_thu_moi_thang:
            kq.append(NhanXet(NHAC, f"Trong tháng {tu.month} đã có {len(thang)} lần tranh thủ."))
        else:
            kq.append(NhanXet(TOT, f"Lần tranh thủ thứ {len(thang) + 1} trong tháng {tu.month}."))

    kq += _quan_so(quan_nhan, khac, dong_doi, tu, den, cd)
    if tu < hom_nay:
        kq.append(NhanXet(NHAC, "Đợt nghỉ này đã qua, sẽ ghi là đã về đúng hẹn." if den < hom_nay else
                          f"Ngày đi {viet(tu)} đã qua, sẽ ghi là đang nghỉ."))
    return sorted(kq, key=lambda n: (CHAN, NHAC, TOT).index(n.muc))


def _quan_so(qn: dict, khac: list[dict], dong_doi: list[dict], tu: date, den: date, cd: CaiDat) -> list[NhanXet]:
    """Ngày đông người vắng nhất trong đơn vị của người xin nghỉ; chỉ huy đơn vị có vắng hết không."""
    cung = {q["id"] for q in dong_doi if q["don_vi_id"] == qn["don_vi_id"]} | {qn["id"]}
    chi_huy = {q["id"] for q in dong_doi if q["id"] in cung and danh_muc.la_chi_huy(q["chuc_vu"])}
    dong_nhat, ngay_dong, thieu = 0, tu, None
    for d in cac_ngay(tu, den):
        vang = {x["quan_nhan_id"] for x in khac if x["quan_nhan_id"] in cung and vang_ngay(x, d)} | {qn["id"]}
        if len(vang) > dong_nhat:
            dong_nhat, ngay_dong = len(vang), d
        if thieu is None and len(chi_huy) > 1 and qn["id"] in chi_huy and chi_huy <= vang:
            thieu = d
    kq = []
    ten = qn["don_vi"]
    if thieu:
        kq.append(NhanXet(NHAC, f"Ngày {viet(thieu, False)} không còn chỉ huy nào ở lại {ten}."))
    if dong_nhat > max(1, len(cung) * cd.vang_toi_da / 100):
        kq.append(NhanXet(NHAC, f"{ten}: ngày {viet(ngay_dong, False)} sẽ vắng {dong_nhat} trên {len(cung)} đồng chí, "
                                f"vượt mức {cd.vang_toi_da}%."))
    else:
        kq.append(NhanXet(TOT, f"{ten}: lúc đông nhất vắng {dong_nhat} trên {len(cung)} đồng chí."))
    return kq


def bi_chan(nhan_xet: list[NhanXet]) -> str:
    """Lý do đầu tiên không gửi được đơn, hoặc chuỗi rỗng."""
    return next((n.chu for n in nhan_xet if n.muc == CHAN), "")
