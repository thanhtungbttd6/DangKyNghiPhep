from datetime import date, timedelta
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import ProxyHandler, build_opener

import pytest

from dangkynghiphep.dich_vu.tram_dien_thoai import TramDienThoai, noi_bo

_mo = build_opener(ProxyHandler({})).open


@pytest.fixture
def tram(kho):
    nhan = []
    t = TramDienThoai(kho.duong_dan, nhan.append)
    t.url, t.nhan = t.mo("127.0.0.1", 0), nhan
    yield t
    t.tat()


def gui(url, **o):
    try:
        with _mo(url, urlencode(o).encode() if o else None, timeout=5) as r:
            return r.status, r.read().decode()
    except HTTPError as e:
        return e.code, e.read().decode()


def don(**k):
    t = date.today() + timedelta(3)
    return {"ma": "qn0003", "nam_sinh": "1990", "loai": "tranh_thu", "tu_ngay": t, "den_ngay": t + timedelta(1), "gio_di": "17:00",
            "gio_ve": "18:00", "noi_nghi": "Hà Nam", "ly_do": "Thăm gia đình", **k}


def test_dang_ky_bang_dien_thoai(tram, kho):
    assert gui(tram.url)[0] == 200
    ma, trang = gui(tram.url, ma="QN0003", nam_sinh="1990")
    assert ma == 200 and "Lê Văn Giả" in trang and "Nguyễn Văn Thử" not in trang
    assert "Đã gửi đơn" in gui(tram.url, **don())[1]
    d = kho.cac_don()[0]
    assert (d["trang_thai"], d["cach_dang_ky"], d["quan_nhan_id"]) == ("cho_chi_huy", "dien_thoai", 3)
    assert tram.nhan == [d["id"]]
    assert "trùng ngày" in gui(tram.url, **don())[1]


def test_sai_dia_chi_sai_nam_sinh(tram, kho):
    goc = tram.url.rsplit("/", 1)[0]
    assert gui(goc + "/")[0] == gui(goc + "/abc", ma="QN0003", nam_sinh="1990")[0] == 404
    for _ in range(8):
        assert "chưa đúng" in gui(tram.url, ma="QN0003", nam_sinh="1991")[1]
    assert gui(tram.url, ma="QN0003", nam_sinh="1990")[0] == 429


@pytest.mark.parametrize("sua", [{"den_ngay": "9999-12-31"}, {"loai": "khac"}, {"tu_ngay": "abc"}, {"gio_di": "99"},
                                 {"tu_ngay": "2020-01-01"}])
def test_noi_dung_sai_khong_lam_hong(tram, kho, sua):
    ma, trang = gui(tram.url, **don(**sua))
    assert ma == 200 and "class=loi" in trang
    assert not kho.cac_don()


def test_khong_chay_ma_la(tram):
    trang = gui(tram.url, **don(noi_nghi='"><script>x</script>', ly_do=" "))[1]
    assert "<script>" not in trang


def test_chi_nhan_mang_noi_bo():
    assert noi_bo("192.168.1.5") and noi_bo("10.0.0.2")
    assert not noi_bo("8.8.8.8") and not noi_bo("127.0.0.1")
