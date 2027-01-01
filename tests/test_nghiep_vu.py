from datetime import date

import pytest

from dangkynghiphep.nghiep_vu import phep
from dangkynghiphep.nghiep_vu.phep import CaiDat
from dangkynghiphep.nghiep_vu.thoi_gian import dem_ngay, doc_thang, khoang


@pytest.mark.parametrize("nhap_ngu, cong, ngay", [
    ("2013-02", 0, 20), ("2012-12", 0, 25), ("2002-12", 0, 30), ("2002-09", 10, 40), ("", 5, 25)])
def test_tieu_chuan_theo_thong_tu_56(nhap_ngu, cong, ngay):
    assert phep.tieu_chuan(nhap_ngu, cong, 2027, CaiDat()) == ngay


def test_duong_di_cua_don():
    cd = CaiDat()
    assert phep.cac_buoc("phep", True, cd) == ["cho_don_vi", "cho_chi_huy", "cho_cap_tren", "da_duyet"]
    assert phep.cac_buoc("tranh_thu", True, cd) == ["cho_don_vi", "cho_chi_huy", "da_duyet"]
    assert phep.cac_buoc("tranh_thu", False, cd) == ["cho_chi_huy", "da_duyet"]
    assert phep.cac_buoc("phep", True, CaiDat(cap="dai_doi", cap_tren_duyet="khong")) == ["cho_chi_huy", "da_duyet"]


def test_dem_ngay_nghi():
    t, d = date(2027, 1, 4), date(2027, 1, 17)          # Thứ Hai đến Chủ nhật tuần sau
    assert dem_ngay(t, d) == 14
    assert phep.so_ngay_nghi("phep", t, d, 2, CaiDat()) == 12
    assert phep.so_ngay_nghi("phep", t, d, 0, CaiDat(bo_cuoi_tuan=1)) == 10
    assert phep.so_ngay_nghi("tranh_thu", t, d, 2, CaiDat(bo_cuoi_tuan=1)) == 14


def test_doc_thang_nhap_ngu():
    assert doc_thang("9/2015") == doc_thang("09-2015") == doc_thang(date(2015, 9, 1)) == "2015-09"
    with pytest.raises(ValueError):
        doc_thang("13/2015")


def test_viet_khoang_ngay():
    assert khoang("2027-01-08", "2027-01-10") == "08/01 – 10/01/2027"
