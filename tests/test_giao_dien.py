from datetime import date, timedelta

import pytest
from PySide6.QtWidgets import QScrollArea

from dangkynghiphep.du_lieu.so_mau import mo_so
from dangkynghiphep.giao_dien.man_hinh.co_so import dat_ngay, doc_ngay


@pytest.fixture(autouse=True)
def hop_thoai_tu_dong_y(app, monkeypatch):
    """Hộp thoại chờ người bấm; khi kiểm thử thì mở lên rồi coi như đã bấm đồng ý."""
    from dangkynghiphep.giao_dien.hop_thoai import HopThoai

    def mo(self):
        self.show()
        app.processEvents()
        self.hide()
        return 1
    monkeypatch.setattr(HopThoai, "exec", mo)


@pytest.fixture(params=["mau", "that"])
def cua_so(app, request):
    from dangkynghiphep.giao_dien.cua_so_chinh import CuaSoChinh
    k = mo_so(request.param)
    cs = CuaSoChinh(k)
    cs.resize(1180, 700)
    cs.show()
    yield cs
    cs.close()
    k.dong()


def test_mo_moi_man_hinh_khong_tran_khung(app, cua_so):
    from dangkynghiphep.giao_dien.cua_so_chinh import PHAN_HE
    for ma, *_ in PHAN_HE:
        cua_so.mo(ma, False)
        for _ in range(4):
            app.processEvents()
        for v in cua_so.man_hinh[ma].findChildren(QScrollArea):
            if v.isVisible() and v.widget():
                assert v.widget().width() <= v.viewport().width(), ma


def test_nhap_sua_ghi_ve_tren_man_hinh(app, mau):
    """Đi trọn một đợt nghỉ bằng chính các nút trên màn hình."""
    from dangkynghiphep.giao_dien import don_nghi
    from dangkynghiphep.giao_dien.cua_so_chinh import CuaSoChinh
    cs = CuaSoChinh(mau)
    cs.show()
    cs.mo("dang_ky", False)
    m = cs.man_hinh["dang_ky"]
    da_co = {d["id"] for d in mau.cac_don()}
    co_don = {d["quan_nhan_id"] for d in mau.cac_don(("da_duyet", "dang_nghi"))}
    q = next(x for x in mau.cac_quan_nhan() if x["id"] not in co_don)
    m.tim.setText(q["ho_ten"])
    m._enter()
    assert m.qn["id"] == q["id"]
    m.nut_loai["tranh_thu"].click()
    dat_ngay(m.tu, date.today() - timedelta(1))
    dat_ngay(m.den, date.today() + timedelta(1))
    assert m.nut_gui.isEnabled()
    m.nut_gui.click()
    i, = (d["id"] for d in mau.cac_don() if d["id"] not in da_co)
    assert mau.don(i)["trang_thai"] == "dang_nghi" and m.qn is None and m.vua_nhap == [i]
    cs._di_toi("sua", i)
    assert doc_ngay(m.den) == date.today() + timedelta(1)
    dat_ngay(m.den, date.today() + timedelta(2))
    m.nut_gui.click()
    assert mau.don(i)["den_ngay"] == str(date.today() + timedelta(2)) and m.dang_sua is None
    assert don_nghi.ghi_ve(cs, mau, mau.don(i)) and mau.don(i)["trang_thai"] == "da_ve"
    qua = next(c for c in mau.tong_quan()["canh_bao"] if c.loai == "qua_han").don      # quá hạn: hỏi giờ về, mặc định đúng hẹn
    assert don_nghi.ghi_ve(cs, mau, qua) and mau.don(qua["id"])["ve_luc"] == f"{qua['den_ngay']}T{qua['gio_ve']}:00"
    cs.close()


def test_thong_bao_moi_viec_mot_lan(app, mau):
    from PySide6.QtWidgets import QWidget

    from dangkynghiphep.giao_dien.nhac_viec import NhacViec
    w = QWidget()
    n, ds = NhacViec(w), mau.tong_quan()["canh_bao"]
    sap = [c for c in ds if c.loai == "sap_ve"]
    con = [c for c in ds if c is not sap[0]]
    assert "quá hạn chưa về" in n.xem(con)
    assert n.xem(con) == ""
    assert n.xem(ds).startswith(sap[0].ten)
    assert n.xem(ds) == ""


def test_chuyen_so(app):
    from dangkynghiphep.cau_hinh import so_dang_dung
    from dangkynghiphep.ung_dung import PhienLamViec
    p = PhienLamViec("mau")
    so = len(p.kho.cac_quan_nhan())
    p.doi("that")
    assert not p.kho.cac_quan_nhan() and so_dang_dung() == "that"
    p.doi("mau", True)
    assert len(p.kho.cac_quan_nhan()) == so
    p.cua_so.close()
    p.kho.dong()
