"""Báo cáo thống kê: Word để ký, nộp; Excel để lọc, tính tiếp."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from dangkynghiphep.nghiep_vu import danh_muc
from dangkynghiphep.nghiep_vu.phep import CaiDat, so_ngay_thuc
from dangkynghiphep.nghiep_vu.thoi_gian import viet
from dangkynghiphep.nghiep_vu.thong_ke import nhan_dinh

COT_NGUOI = [("STT", 5), ("Họ và tên", 25), ("Cấp bậc", 12), ("Chức vụ", 24), ("Đơn vị", 20), ("Lượt phép", 8),
             ("Lượt tranh thủ", 9), ("Phép cả năm", 9), ("Đã nghỉ", 8), ("Còn lại", 8)]
COT_DON = [("Số giấy", 12), ("Họ và tên", 25), ("Đơn vị", 20), ("Loại nghỉ", 16), ("Từ ngày", 12), ("Đến ngày", 12),
           ("Số ngày", 8), ("Nơi nghỉ", 24), ("Lý do", 28), ("Trạng thái", 16)]


def _hang_nguoi(s: dict) -> list[list]:
    return [[i, n["ho_ten"], n["cap_bac"], n["chuc_vu"], n["don_vi"], n["lan_phep"], n["lan_tranh_thu"], n["tieu_chuan"],
             n["da_dung"], n["con"]] for i, n in enumerate(s["nguoi"], 1)]


def xuat_excel(duong_dan: Path | str, s: dict, cac_don: list[dict], cd: CaiDat) -> Path:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    canh = Side(style="thin", color="A8B0BF")
    vien = Border(left=canh, right=canh, top=canh, bottom=canh)

    def trang(ws, tieu_de: str, cot, hang) -> None:
        ws["A1"] = f"{cd.ten_don_vi.upper()} – {tieu_de}"
        ws["A1"].font = Font(name="Times New Roman", size=14, bold=True)
        ws["A2"] = f"Từ {viet(s['tu'])} đến {viet(s['den'])}. Ngày phép tính cho năm {s['nam']}."
        ws["A2"].font = Font(name="Times New Roman", size=12, italic=True)
        for r, dong in enumerate([[c for c, _ in cot], *hang], 4):
            for k, gia_tri in enumerate(dong, 1):
                o = ws.cell(r, k, gia_tri)
                if o.data_type == "f":              # lý do bắt đầu bằng "=" vẫn là chữ
                    o.data_type = "s"
                o.font = Font(name="Times New Roman", size=12, bold=r == 4, color="FFFFFF" if r == 4 else "000000")
                o.border = vien
                o.alignment = Alignment(vertical="center", wrap_text=True,
                                        horizontal="center" if r == 4 or not isinstance(gia_tri, str) else "left")
                if r == 4:
                    o.fill = PatternFill("solid", fgColor="2F4BE0")
        for k, (_, rong) in enumerate(cot, 1):
            ws.column_dimensions[get_column_letter(k)].width = rong
        ws.freeze_panes = "A5"
        ws.auto_filter.ref = f"A4:{get_column_letter(len(cot))}{4 + max(1, len(hang))}"
        ws.page_setup.orientation, ws.page_setup.paperSize = "landscape", ws.PAPERSIZE_A4
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToHeight = 0
        ws.print_title_rows = "4:4"

    so = Workbook()
    so.active.title = "Từng đồng chí"
    trang(so.active, "Theo dõi nghỉ phép, tranh thủ", COT_NGUOI, _hang_nguoi(s))
    trang(so.create_sheet("Sổ nghỉ"), "Sổ ghi các lượt nghỉ", COT_DON, [
        [d["ma"], d["ho_ten"], d["don_vi"], danh_muc.LOAI_NGHI[d["loai"]], viet(d["tu_ngay"]), viet(d["den_ngay"]),
         so_ngay_thuc(d, cd), d["noi_nghi"], d["ly_do"], danh_muc.TRANG_THAI[d["trang_thai"]][0]]
        for d in cac_don])
    try:
        so.save(duong_dan)
    except PermissionError:
        raise ValueError("Không ghi được. File này có đang mở trong Excel không?") from None
    return Path(duong_dan)


def xuat_word(duong_dan: Path | str, s: dict, pham_vi: str, cd: CaiDat, hom_nay: date | None = None) -> Path:
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH as CAN
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt

    hom_nay = hom_nay or date.today()
    doc = Document()
    kieu = doc.styles["Normal"]
    kieu.font.name, kieu.font.size = "Times New Roman", Pt(14)
    kieu.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Times New Roman")
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin = Cm(3), Cm(1.5), Cm(2), Cm(2)

    def doan(cho, chu, co=14, dam=False, nghieng=False, can=CAN.CENTER, sau=0, dau=False):
        p = cho.paragraphs[0] if dau else cho.add_paragraph()
        p.alignment, p.paragraph_format.space_after, p.paragraph_format.space_before = can, Pt(sau), Pt(0)
        r = p.add_run(chu)
        r.font.size, r.bold, r.italic = Pt(co), dam, nghieng
        return p

    def khung(rong, hang=1, ke=False):
        t = doc.add_table(rows=hang, cols=len(rong), style="Table Grid" if ke else None)
        t.alignment, t.autofit = WD_TABLE_ALIGNMENT.CENTER, False
        for c, r in zip(t.columns, rong):       # ghi cả bề rộng cột: có phần mềm chỉ đọc số này, không đọc bề rộng ô
            c.width = Cm(r)
        for h in t.rows:
            for o, r in zip(h.cells, rong):
                o.width = Cm(r)
        return t

    def bang(cot, hang):
        t = khung([r for _, r in cot], len(hang) + 1, True)
        cac_hang = list(t.rows)
        lap = OxmlElement("w:tblHeader")
        cac_hang[0]._tr.get_or_add_trPr().append(lap)       # lặp tiêu đề khi sang trang
        for i, h in enumerate(cac_hang):
            h._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
            for o, gia_tri in zip(h.cells, [c for c, _ in cot] if i == 0 else hang[i - 1]):
                doan(o, str(gia_tri), 12, i == 0, dau=True, can=CAN.LEFT if i and isinstance(gia_tri, str) else CAN.CENTER)

    trai, phai = khung([6.5, 10]).rows[0].cells
    doan(trai, cd.cap_tren.upper() or "……………", 13, dau=True)
    doan(trai, cd.ten_don_vi.upper(), 13, True)
    doan(phai, "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", 12, True, dau=True)
    doan(phai, "Độc lập - Tự do - Hạnh phúc", 13, True)
    doan(phai, f"{cd.dia_danh or '……………'}, ngày {hom_nay:%d} tháng {hom_nay:%m} năm {hom_nay.year}", 13, nghieng=True)
    doan(doc, "", 8)
    doan(doc, "BÁO CÁO", dam=True)
    doan(doc, "Kết quả giải quyết nghỉ phép, nghỉ tranh thủ", dam=True)
    doan(doc, f"Từ {viet(s['tu'])} đến {viet(s['den'])}", nghieng=True, sau=10)
    doan(doc, f"1. Đánh giá chung ({pham_vi})", dam=True, can=CAN.LEFT, sau=3)
    doan(doc, nhan_dinh(s), can=CAN.JUSTIFY, sau=3)
    doan(doc, f"Ngày phép năm {s['nam']}: đã dùng {s['da_dung']} trên {s['tieu_chuan']} ngày theo tiêu chuẩn, tính cả đợt sắp nghỉ. Số lượt trở về "
              f"muộn so với giấy nghỉ: {s['ve_muon']}.", can=CAN.JUSTIFY, sau=8)
    doan(doc, "2. Theo đơn vị", dam=True, can=CAN.LEFT, sau=3)
    bang([("Đơn vị", 5), ("Quân số", 2), ("Lượt phép", 2.2), ("Lượt tranh thủ", 2.6), ("Ngày phép đã nghỉ", 2.4),
          ("Ngày phép cả năm", 2.3)],
         [[v["ten"], v["quan_so"], v["lan_phep"], v["lan_tranh_thu"], v["da_dung"], v["tieu_chuan"]] for v in s["don_vi"]])
    doan(doc, "", 8)
    doan(doc, "3. Từng đồng chí", dam=True, can=CAN.LEFT, sau=3)
    bang([("STT", 1.4), ("Họ và tên", 4.3), ("Đơn vị", 3.6), ("Lượt phép", 1.6), ("Lượt TT", 1.5), ("Phép năm", 1.5),
          ("Đã nghỉ", 1.4), ("Còn", 1.2)],
         [[i, n["ho_ten"], n["don_vi"], n["lan_phep"], n["lan_tranh_thu"], n["tieu_chuan"], n["da_dung"], n["con"]]
          for i, n in enumerate(s["nguoi"], 1)])
    doan(doc, "", 8)
    _, ky = khung([8, 8.5]).rows[0].cells
    doan(ky, cd.chuc_vu_ky.upper(), dam=True, dau=True)
    for _ in range(3):
        doan(ky, "")
    doan(ky, cd.nguoi_ky, dam=True)
    try:
        doc.save(str(duong_dan))
    except PermissionError:
        raise ValueError("Không ghi được. File này có đang mở trong Word không?") from None
    return Path(duong_dan)
