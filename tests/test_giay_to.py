from datetime import date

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
    for t in d.tables:          # cột và ô cùng bề rộng, nếu không tiêu ngữ bị rớt chữ khi mở bằng LibreOffice
        assert [c.width for c in t.columns] == [o.width for o in t.rows[0].cells]


def test_in_giay_nghi(app, mau, thu_muc):
    from dangkynghiphep.bao_cao import giay_in
    f = giay_in.xuat_giay_nghi(thu_muc / "g.pdf", mau.cac_don(("da_duyet",))[0], mau.cai_dat)
    assert f.read_bytes().startswith(b"%PDF")
