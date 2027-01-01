"""Giấy nghỉ (khổ A5 ngang) và thẻ QR cá nhân (A4, 10 thẻ một trang). Một hàm vẽ dùng chung cho xem trước, PDF và in."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Callable

from PySide6.QtCore import QMarginsF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPageLayout, QPageSize, QPainter, QPdfWriter, QPen

from dangkynghiphep.bao_cao import ma_qr
from dangkynghiphep.giao_dien.chu_de import MAU_LOAI, PHONG_GIAY, M, phong
from dangkynghiphep.nghiep_vu.phep import CaiDat, can_cap_tren
from dangkynghiphep.nghiep_vu.thoi_gian import viet

GIUA = Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop
TRAI = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop
GIAY_RONG, GIAY_CAO = 210.0, 148.0          # mm
THE_RONG, THE_CAO = 86.0, 54.0


def _chu(p: QPainter, x: float, y: float, rong: float, chu: str, co: float = 4.6, dam=False, nghieng=False, can=TRAI,
         cao: float = 8) -> float:
    """Viết chữ, đơn vị mm. Dài quá thì xuống dòng. Trả chiều cao đã dùng."""
    f = QFont(PHONG_GIAY)
    f.setPixelSize(round(co * 10))
    f.setBold(dam)
    f.setItalic(nghieng)
    p.save()
    p.scale(0.1, 0.1)                       # cỡ chữ theo điểm ảnh là số nguyên: vẽ ở lưới 0,1 mm cho mịn
    p.setFont(f)
    o = p.drawText(QRectF(x * 10, y * 10, rong * 10, cao * 10),
                   int(can) | int(Qt.TextFlag.TextWordWrap) | int(Qt.TextFlag.TextDontClip), chu)
    p.restore()
    return o.height() / 10


def ve_giay_nghi(p: QPainter, don: dict, cd: CaiDat, ngay_ky: date) -> None:
    """Vẽ vào vùng 210 × 148 (đã đặt tỷ lệ 1 đơn vị = 1 mm)."""
    p.setPen(QPen(QColor("#000000"), 0.25))
    _chu(p, 12, 11, 76, (cd.cap_tren or "……………………").upper(), 4.4, can=GIUA)
    _chu(p, 12, 17, 76, cd.ten_don_vi.upper(), 4.4, True, can=GIUA)
    p.drawLine(40, 24, 60, 24)
    _chu(p, 12, 26, 76, f"Số: {don['ma']}", 4.2, can=GIUA)
    _chu(p, 88, 11, 112, "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", 4.4, True, can=GIUA)
    _chu(p, 88, 17, 112, "Độc lập - Tự do - Hạnh phúc", 4.6, True, can=GIUA)
    p.drawLine(118, 24, 170, 24)
    _chu(p, 88, 26, 112, f"{cd.dia_danh or '……………'}, ngày {ngay_ky:%d} tháng {ngay_ky:%m} năm {ngay_ky.year}", 4.4,
         nghieng=True, can=GIUA)
    _chu(p, 10, 36, 190, "GIẤY NGHỈ TRANH THỦ" if don["loai"] == "tranh_thu" else "GIẤY NGHỈ PHÉP", 6.6, True, can=GIUA)

    so_ngay = f"{don['so_ngay']} ngày" + (f", chưa kể {don['ngay_duong']} ngày đi đường" if don["ngay_duong"] else "")
    dong = [
        (f"Đồng chí: {don['ho_ten']}", f"Cấp bậc: {don['cap_bac'] or '……………'}"),
        (f"Chức vụ: {don['chuc_vu'] or '……………'}", f"Đơn vị: {don['don_vi']}"),
        (f"Được nghỉ: {so_ngay}", f"Điện thoại: {don['so_dien_thoai'] or '……………'}"),
        (f"Từ {don['gio_di'].replace(':', ' giờ ')} ngày {viet(don['tu_ngay'])}",
         f"Đến {don['gio_ve'].replace(':', ' giờ ')} ngày {viet(don['den_ngay'])}"),
    ]
    y = 48.0
    for trai, phai in dong:
        cao = max(_chu(p, 20, y, 98, trai, 4.9), _chu(p, 120, y, 76, phai, 4.9))
        y += cao + 1.7
    for chu in (f"Nơi nghỉ: {don['noi_nghi']}", f"Lý do: {don['ly_do']}"):
        y += _chu(p, 20, y, 174, chu, 4.9) + 1.7
    y += _chu(p, 20, y, 174, "Đồng chí có trách nhiệm chấp hành nghiêm kỷ luật quân đội, pháp luật Nhà nước, đăng ký với địa "
                             "phương nơi nghỉ và trở về đơn vị đúng thời gian.", 4.4, nghieng=True)
    ma_qr.ve(p, QRectF(20, 103, 32, 32), don["ma"])
    _chu(p, 16, 135.5, 40, don["ma"], 4, True, can=GIUA)
    _chu(p, 58, 108, 52, "Trực ban quét mã này\nkhi đồng chí rời đơn vị\nvà khi trở về.", 4, nghieng=True)
    cap_tren = can_cap_tren(don["loai"], cd)
    _chu(p, 115, 103, 82, "THỦ TRƯỞNG ĐƠN VỊ" if cap_tren else cd.chuc_vu_ky.upper(), 4.8, True, can=GIUA)
    _chu(p, 115, 109, 82, "(Ký, ghi rõ họ tên, đóng dấu)", 4, nghieng=True, can=GIUA)
    if not cap_tren:
        _chu(p, 115, 133, 82, cd.nguoi_ky, 4.8, True, can=GIUA)


def ve_the(p: QPainter, qn: dict, cd: CaiDat) -> None:
    """Một thẻ 86 × 54 mm (cỡ thẻ ngân hàng)."""
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setPen(QPen(QColor(M.VIEN_DAM), 0.2))
    p.setBrush(QColor("#FFFFFF"))
    p.drawRoundedRect(QRectF(0, 0, THE_RONG, THE_CAO), 3, 3)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(MAU_LOAI["phep"]))
    p.drawRoundedRect(QRectF(0, 0, THE_RONG, 12), 3, 3)
    p.drawRect(QRectF(0, 6, THE_RONG, 6))

    def chu(x, y, rong, cao, noi_dung, co, dam, mau, can=TRAI):
        p.save()
        p.scale(0.1, 0.1)
        p.setFont(phong(co * 10, dam))
        p.setPen(QColor(mau))
        p.drawText(QRectF(x * 10, y * 10, rong * 10, cao * 10), int(can) | int(Qt.TextFlag.TextWordWrap), noi_dung)
        p.restore()
    dam, vua = QFont.Weight.Bold, QFont.Weight.Medium
    chu(5, 3.4, 76, 7, f"THẺ ĐĂNG KÝ NGHỈ  ·  {cd.ten_don_vi.upper()}", 3.3, dam, "#FFFFFF")
    ma_qr.ve(p, QRectF(3, 14.5, 32, 32), qn["ma"])
    chu(3, 46.5, 32, 6, qn["ma"], 3.6, dam, M.CHU, GIUA)
    chu(38, 17, 45, 15, qn["ho_ten"], 4.7, dam, M.CHU)
    chu(38, 31, 45, 5, qn["cap_bac"], 3.3, vua, M.CHU_PHU)
    chu(38, 36, 45, 9, qn["chuc_vu"], 3.3, vua, M.CHU_PHU)
    chu(38, 46, 45, 5, qn["don_vi"], 3.3, dam, M.LAM_DAM)


def _trang(thiet_bi, p: QPainter, rong_mm: float) -> None:
    """Đặt tỷ lệ để vẽ bằng mm trên toàn trang giấy."""
    ti_le = thiet_bi.width() / rong_mm
    p.scale(ti_le, ti_le)


def dat_trang(thiet_bi, kho_giay: QPageSize.PageSizeId, ngang: bool) -> None:
    """``thiet_bi``: ``QPdfWriter`` hoặc ``QPrinter``."""
    thiet_bi.setPageLayout(QPageLayout(
        QPageSize(kho_giay), QPageLayout.Orientation.Landscape if ngang else QPageLayout.Orientation.Portrait,
        QMarginsF(0, 0, 0, 0)))


def _pdf(duong_dan: Path | str, tieu_de: str) -> QPdfWriter:
    w = QPdfWriter(str(duong_dan))
    w.setResolution(300)
    w.setTitle(tieu_de)
    return w


def _ve_len(thiet_bi, ve: Callable[[QPainter], None]) -> None:
    p = QPainter()
    if not p.begin(thiet_bi):
        raise ValueError("Không ghi được. File có đang mở ở chương trình khác không?")
    try:
        ve(p)
    finally:
        p.end()


def xuat_giay_nghi(duong_dan: Path | str, don: dict, cd: CaiDat, ngay_ky: date | None = None) -> Path:
    w = _pdf(duong_dan, f"Giấy nghỉ {don['ma']}")
    dat_trang(w, QPageSize.PageSizeId.A5, True)
    in_giay_nghi(w, don, cd, ngay_ky)
    return Path(duong_dan)


def in_giay_nghi(thiet_bi, don: dict, cd: CaiDat, ngay_ky: date | None = None) -> None:
    def ve(p):
        _trang(thiet_bi, p, GIAY_RONG)
        ve_giay_nghi(p, don, cd, ngay_ky or date.today())
    _ve_len(thiet_bi, ve)


def xuat_the(duong_dan: Path | str, cac_quan_nhan: list[dict], cd: CaiDat) -> Path:
    """Thẻ xếp 2 cột 5 hàng trên giấy A4, cắt theo viền."""
    w = _pdf(duong_dan, "Thẻ QR đăng ký nghỉ")
    dat_trang(w, QPageSize.PageSizeId.A4, False)

    def ve(p):
        _trang(w, p, 210)
        for i, q in enumerate(cac_quan_nhan):
            if i and i % 10 == 0:
                w.newPage()
            p.save()
            p.translate(16 + (i % 2) * (THE_RONG + 6), 10 + (i % 10 // 2) * (THE_CAO + 2))
            ve_the(p, q, cd)
            p.restore()
    _ve_len(w, ve)
    return Path(duong_dan)
