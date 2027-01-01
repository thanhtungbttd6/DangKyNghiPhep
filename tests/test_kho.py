from datetime import date, datetime, timedelta

import pytest

HN = date.today()


def don(kho, so=1, loai="phep", sau=5, dai=5, **k):
    return kho.dang_ky({"quan_nhan_id": so, "loai": loai, "tu_ngay": HN + timedelta(sau), "den_ngay": HN + timedelta(sau + dai - 1),
                        "noi_nghi": "Hà Nam", "ly_do": "Thăm gia đình", **k})


def test_so_that_moi_phai_trong():
    from dangkynghiphep.du_lieu.so_mau import mo_so
    k = mo_so("that")
    assert not k.cac_quan_nhan() and not k.cac_don_vi() and not k.cac_don() and not k.la_mau
    k.dong()


def test_ho_ten_ma_sdt_chuan(kho):
    q = kho.quan_nhan(1)
    assert (q["ho_ten"], q["ma"], q["so_dien_thoai"]) == ("Nguyễn Văn Thử", "QN0001", "0900000001")
    assert kho.quan_nhan_theo_ma(" qn0002 ")["id"] == 2
    assert [x["id"] for x in kho.cac_quan_nhan(tim="gia")] == [3]


def test_tu_dang_ky_den_khi_ve(kho):
    i = don(kho)
    assert [kho.dong_y(i) for _ in range(3)] == ["cho_chi_huy", "cho_cap_tren", "da_duyet"]
    with pytest.raises(ValueError):
        kho.dong_y(i)
    kho.ghi_di(i)
    assert kho.tong_quan()["co_mat"] == 2
    kho.ghi_ve(i)
    assert kho.don(i)["trang_thai"] == "da_ve"
    assert [d["hanh_dong"] for d in kho.dien_bien(i)] == ["dang_ky", "dong_y", "dong_y", "dong_y", "di", "ve"]


def test_bam_nham_thi_quay_lai_tung_buoc(kho):
    i = don(kho, 3, "tranh_thu", dai=2)
    kho.dong_y(i)
    kho.ghi_di(i)
    assert kho.quay_lai(i) == "da_duyet"
    assert kho.don(i)["di_luc"] is None
    assert kho.viec_truoc(i) is None


def test_khong_duyet_phai_co_ly_do_va_tra_lai_ngay_phep(kho):
    i = don(kho, sau=3)
    nam = (HN + timedelta(3)).year
    con = kho.phep_nam(kho.quan_nhan(1), nam)["con"]
    with pytest.raises(ValueError):
        kho.khong_duyet(i, "  ")
    kho.khong_duyet(i, "Đơn vị đang huấn luyện")
    assert kho.phep_nam(kho.quan_nhan(1), nam)["con"] == con + 5


@pytest.mark.parametrize("sua, loi", [
    ({"dai": 0}, "trước ngày đi"), ({"dai": 21}, "chỉ còn"), ({"dai": 200}, "quá dài"), ({"loai": "dac_biet", "dai": 11}, "không quá 10"),
    ({"noi_nghi": " "}, "nơi nghỉ"), ({"dai": 1, "gio_di": "17:00", "gio_ve": "07:00"}, "Giờ về"), ({"ngay_duong": 5}, "đi đường")])
def test_don_khong_hop_le(kho, sua, loi):
    with pytest.raises(ValueError, match=loi):
        don(kho, **sua)
    assert not kho.cac_don()


def test_trung_ngay_va_nhac_het_chi_huy(kho):
    i = don(kho)
    with pytest.raises(ValueError, match="trùng ngày"):
        don(kho, 1, "tranh_thu", 6, 2)
    for _ in range(3):
        kho.dong_y(i)
    nx = kho.xem_truoc({"quan_nhan_id": 2, "loai": "tranh_thu", "tu_ngay": HN + timedelta(6), "den_ngay": HN + timedelta(7)})
    assert any("không còn chỉ huy" in n.chu for n in nx)


def test_ve_som_chi_tinh_ngay_da_nghi(kho):
    i = don(kho, sau=-9, dai=10)
    for _ in range(3):
        kho.dong_y(i)
    kho.ghi_di(i, datetime.now() - timedelta(9))
    kho.ghi_ve(i, datetime.now() - timedelta(5))
    nam = (HN - timedelta(9)).year
    assert kho.phep_nam(kho.quan_nhan(1), nam)["da_dung"] == 5


def test_qua_han(kho):
    i = don(kho, 3, "tranh_thu", -4, 2)
    kho.dong_y(i)
    kho.ghi_di(i)
    assert [d["id"] for d in kho.tong_quan()["qua_han"]] == [i]


def test_ma_pin(kho):
    assert not kho.co_pin()
    with pytest.raises(ValueError):
        kho.dat_pin("12a4")
    kho.dat_pin("2468")
    assert kho.dung_pin("2468") and not kho.dung_pin("1357")
    assert "2468" not in kho.lay_thong_tin("pin")
    kho.dat_pin("")
    assert not kho.co_pin()


def test_khong_xoa_don_vi_con_nguoi_va_khong_cho_chuyen_khi_con_don(kho):
    with pytest.raises(ValueError):
        kho.xoa_don_vi(1)
    i = don(kho)
    with pytest.raises(ValueError):
        kho.cho_chuyen(1)
    kho.huy(i)
    kho.cho_chuyen(1)
    assert len(kho.cac_quan_nhan()) == 2


@pytest.mark.parametrize("luc", ["2027-01-01T08:00:00", "2027-03-01T08:00:00", "2028-02-29T20:00:00", "2027-12-31T23:30:00"])
def test_du_lieu_mau_ngay_nao_cung_du(luc):
    from dangkynghiphep.du_lieu.so_mau import mo_so
    gio = datetime.fromisoformat(luc)
    k = mo_so("mau", bay_gio=gio)
    tq = k.tong_quan(gio)
    assert k.la_mau and 25 <= tq["quan_so"] <= 40 and tq["cho_duyet"] and tq["qua_han"] and tq["vang"] and tq["sap_di"]
    k.dong()


def test_du_lieu_mau_doi_ngay_giu_viec_da_thu():
    from dangkynghiphep.du_lieu.so_mau import mo_so
    k = mo_so("mau", bay_gio=datetime(2027, 1, 4, 8))
    i = k.cac_don(("cho_chi_huy",))[0]
    k.dong_y(i["id"], luc=datetime(2027, 1, 4, 9))
    k.dong()
    k = mo_so("mau", bay_gio=datetime(2027, 1, 14, 8))
    assert k.don(i["id"])["trang_thai"] != "cho_chi_huy"
    assert date.fromisoformat(k.don(i["id"])["tu_ngay"]) - date.fromisoformat(i["tu_ngay"]) == timedelta(10)
    k.dong()


def test_sao_luu_khoi_phuc(kho, mau, thu_muc):
    from dangkynghiphep.du_lieu import sao_luu
    don(kho)
    ban = sao_luu.sao_luu(kho, thu_muc / "ban.db")
    kho.huy(1)
    cu = sao_luu.khoi_phuc(kho, ban)
    assert cu.exists() and kho.don(1)["trang_thai"] == "cho_don_vi"
    with pytest.raises(ValueError, match="Không trộn"):
        sao_luu.khoi_phuc(mau, ban)
    (thu_muc / "la.db").write_text("không phải sổ", encoding="utf-8")
    with pytest.raises(ValueError, match="không phải bản sao lưu"):
        sao_luu.khoi_phuc(kho, thu_muc / "la.db")
