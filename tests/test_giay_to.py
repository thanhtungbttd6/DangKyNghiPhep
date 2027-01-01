from datetime import date

import pytest
from openpyxl import load_workbook


def test_nhap_excel(kho, thu_muc):
    from dangkynghiphep.du_lieu import excel
    f = thu_muc / "ds.xlsx"
    excel.tao_bieu_mau(f, [v["ten"] for v in kho.cac_don_vi()])
    so = load_workbook(f)
    hang = 4
    for dong in (["phạm văn mới", "Đại uý", "Lái xe", "đại đội 1", "QNCN", 1992, "09/2011", "Nam Định", "0900000009", 5],
                 ["Sai Đơn Vị", "", "", "Đại đội 9"], ["Nguyễn Văn Thử", "", "", "c1", "", 1990]):
        for i, o in enumerate(dong, 1):
            so.active.cell(hang, i, o)
        hang += 1
    so.save(f)
    tot, loi = excel.doc_danh_sach(f, kho.cac_don_vi(), kho.cac_quan_nhan())
    assert len(tot) == 1 and len(loi) == 2
    kho.luu_nhieu_quan_nhan(tot)
    q = kho.cac_quan_nhan(tim="Phạm Văn Mới")[0]
    assert (q["loai"], q["nhap_ngu"], q["cong_them"], q["so_dien_thoai"]) == ("qncn", "2011-09", 5, "0900000009")


def test_xuat_thong_ke(mau, thu_muc):
    from docx import Document

    from dangkynghiphep.bao_cao import bang_bieu
    nam = date.today().year
    s = mau.thong_ke(date(nam - 1, 1, 1), date(nam, 12, 31))
    bang_bieu.xuat_excel(thu_muc / "a.xlsx", s, mau.cac_don(), mau.cai_dat)
    assert any("Nguyễn Văn Hải" in str(o) for ws in load_workbook(thu_muc / "a.xlsx") for h in ws.values for o in h)
    bang_bieu.xuat_word(thu_muc / "a.docx", s, "Toàn đơn vị", mau.cai_dat)
    d = Document(str(thu_muc / "a.docx"))
    assert "Nguyễn Văn Hải" in " ".join(c.text for t in d.tables for r in t.rows for c in r.cells)


@pytest.mark.parametrize("ma", ["QN0012", "P27-0012", "T27-0001", "http://192.168.1.20:8765/Ab3dE_9k"])
def test_ma_qr_tao_ra_thi_doc_lai_duoc(app, ma):
    import numpy as np
    from PySide6.QtGui import QImage

    from dangkynghiphep.bao_cao import ma_qr
    from dangkynghiphep.giao_dien.may_quet import doc_ma
    a = ma_qr.anh(ma, 260).toImage().convertToFormat(QImage.Format.Format_Grayscale8)
    m = np.frombuffer(a.constBits(), np.uint8).reshape(a.height(), a.bytesPerLine())[:, :a.width()]
    assert doc_ma(np.pad(m, 40, constant_values=255)) == ma


def test_in_giay_va_the(app, mau, thu_muc):
    from dangkynghiphep.bao_cao import giay_in
    for f in (giay_in.xuat_giay_nghi(thu_muc / "g.pdf", mau.cac_don(("da_duyet",))[0], mau.cai_dat),
              giay_in.xuat_the(thu_muc / "t.pdf", mau.cac_quan_nhan(), mau.cai_dat)):
        assert f.read_bytes().startswith(b"%PDF")
