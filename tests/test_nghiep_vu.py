from datetime import date, datetime

import pytest

from dangkynghiphep.nghiep_vu import canh_bao, phep
from dangkynghiphep.nghiep_vu.phep import CaiDat
from dangkynghiphep.nghiep_vu.thoi_gian import dem_ngay, doc_thang, khoang


@pytest.mark.parametrize("nhap_ngu, cong, ngay", [
    ("2013-02", 0, 20), ("2012-12", 0, 25), ("2002-12", 0, 30), ("2002-09", 10, 40), ("", 5, 25)])
def test_tieu_chuan_theo_thong_tu_56(nhap_ngu, cong, ngay):
    assert phep.tieu_chuan(nhap_ngu, cong, 2027, CaiDat()) == ngay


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


def _don(i, quan_nhan, tu, den, tt="da_duyet", loai="phep", so=5):
    return {"id": i, "quan_nhan_id": quan_nhan, "ho_ten": f"Người {quan_nhan}", "don_vi": "Đại đội 1", "loai": loai, "tu_ngay": tu, "den_ngay": den,
            "gio_di": "07:00", "gio_ve": "17:00", "trang_thai": tt, "so_ngay": so, "ngay_duong": 0, "ve_luc": None}


def _bao(don, gio, cd=None):
    qn = [{"id": i, "ho_ten": f"Người {i}", "don_vi_id": 1, "don_vi": "Đại đội 1", "chuc_vu": cv, "nhap_ngu": "", "cong_them": 0}
          for i, cv in enumerate(("Đại đội trưởng", "Chính trị viên đại đội", "Lái xe", "Lái xe"), 1)]
    return [(c.loai, c.chu) for c in canh_bao.lap(qn, don, [{"id": 1, "ten": "Đại đội 1"}], cd or CaiDat(), datetime.fromisoformat(gio))]


def test_canh_bao_het_han_nghi():
    don = [_don(1, 3, "2027-03-01", "2027-03-05", "dang_nghi")]
    assert _bao(don, "2027-03-02T08:00") == []
    assert _bao(don, "2027-03-03T08:00")[0][0] == "sap_ve"
    assert _bao(don, "2027-03-05T16:59")[0] == ("sap_ve", "Đại đội 1. Hết hạn hôm nay, 17:00")
    assert _bao(don, "2027-03-05T17:01")[0][0] == "qua_han"
    assert "quá 3 ngày" in _bao(don, "2027-03-08T08:00")[0][1]


def test_canh_bao_quan_so_va_chi_huy():
    kq = _bao([_don(1, 1, "2027-03-10", "2027-03-12"), _don(2, 2, "2027-03-12", "2027-03-14")], "2027-03-02T08:00")
    assert kq == [("quan_so", "Ngày 12/03 không còn chỉ huy nào ở lại. Ngày 12/03 vắng 2 trên 4 đồng chí")]


def test_canh_bao_con_phep_cuoi_nam():
    don = [_don(1, 3, "2027-02-01", "2027-02-20", "da_ve", so=20), _don(2, 4, "2027-04-01", "2027-04-05", "da_ve")]
    assert _bao(don, "2027-09-30T08:00") == []
    kq = _bao(don, "2027-12-20T08:00")
    assert [k for k, _ in kq] == ["phep_nam"] * 3 and "Còn 20 ngày phép, năm nay chỉ còn 12 ngày" in kq[0][1]
    assert _bao(don, "2027-09-30T08:00", CaiDat(nhac_phep_tu_thang=7))
