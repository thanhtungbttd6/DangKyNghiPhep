import pytest
from PySide6.QtWidgets import QScrollArea

from dangkynghiphep.du_lieu.so_mau import mo_so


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


def test_dang_ky_duyet_di_ve_tren_man_hinh(app, mau):
    """Đi trọn một đợt nghỉ bằng chính các nút trên màn hình."""
    from dangkynghiphep.giao_dien.cua_so_chinh import CuaSoChinh
    cs = CuaSoChinh(mau)
    cs.show()
    cs.mo("dang_ky", False)
    m = cs.man_hinh["dang_ky"]
    da_co = {d["id"] for d in mau.cac_don()}
    co_don = {d["quan_nhan_id"] for d in mau.cac_don(("cho_don_vi", "cho_chi_huy", "cho_cap_tren", "da_duyet", "dang_nghi"))}
    q = next(x for x in mau.cac_quan_nhan() if x["id"] not in co_don)
    m.tim.setText(q["ma"])
    m._enter()
    assert m.qn["id"] == q["id"]
    m.nut_loai["tranh_thu"].click()
    assert m.nut_gui.isEnabled()
    m.nut_gui.click()
    moi = [d for d in mau.cac_don() if d["id"] not in da_co]
    assert len(moi) == 1 and moi[0]["loai"] == "tranh_thu"
    while mau.don(moi[0]["id"])["trang_thai"] != "da_duyet":
        mau.dong_y(moi[0]["id"])
    cs.mo("quet_ma", False)
    quet = cs.man_hinh["quet_ma"]
    for het in ("dang_nghi", "da_ve"):
        quet.xem_ma(moi[0]["ma"])
        quet._ghi(mau.don(moi[0]["id"]))
        assert mau.don(moi[0]["id"])["trang_thai"] == het
    for ma in ("", "QN9999", "https://example.com", "ABC"):
        quet.xem_ma(ma)
    cs.close()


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
