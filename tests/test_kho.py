from datetime import date, datetime, time, timedelta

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


def test_nhap_xong_la_co_hieu_luc_den_ngay_thi_tu_di(kho):
    i = don(kho)
    assert kho.don(i)["trang_thai"] == "da_duyet"
    assert kho.cap_nhat_ngay_di() == 0
    gio_di = datetime.combine(HN + timedelta(5), time(7))
    assert kho.cap_nhat_ngay_di(gio_di - timedelta(minutes=1)) == 0
    assert kho.cap_nhat_ngay_di(gio_di) == 1
    assert kho.don(i)["trang_thai"] == "dang_nghi" and kho.tong_quan()["co_mat"] == 2


def test_nhap_bo_sung_dot_da_qua_va_dot_dang_nghi(kho):
    a, b = don(kho, 1, sau=-20), don(kho, 2, sau=-2)
    assert kho.don(a)["trang_thai"] == "da_ve" and kho.don(a)["ve_luc"][:10] == kho.don(a)["den_ngay"]
    assert kho.don(b)["trang_thai"] == "dang_nghi"
    with pytest.raises(ValueError, match="trùng ngày"):
        don(kho, 1, sau=-20)


def test_sua_va_gia_han(kho):
    i = don(kho, sau=-3, dai=5)
    kho.sua_don(i, {"loai": "phep", "tu_ngay": HN - timedelta(3), "den_ngay": HN + timedelta(4), "noi_nghi": "Hà Nam"})
    d = kho.don(i)
    assert (d["so_ngay"], d["trang_thai"], d["ma"][0]) == (8, "dang_nghi", "P")
    kho.sua_don(i, {"loai": "tranh_thu", "tu_ngay": HN + timedelta(3), "den_ngay": HN + timedelta(4)})
    d = kho.don(i)
    assert (d["trang_thai"], d["di_luc"], d["ma"][0]) == ("da_duyet", None, "T")
    assert [v["hanh_dong"] for v in kho.dien_bien(i)] == ["dang_ky", "sua", "sua"]
    with pytest.raises(ValueError, match="chỉ còn"):
        kho.sua_don(i, {"loai": "phep", "tu_ngay": HN + timedelta(3), "den_ngay": HN + timedelta(40)})
    assert kho.don(i)["loai"] == "tranh_thu"


def test_bam_nham_thi_quay_lai(kho):
    i = don(kho, 3, "tranh_thu", -1, 3)
    kho.ghi_ve(i)
    assert kho.quay_lai(i) == "dang_nghi" and kho.don(i)["ve_luc"] is None
    assert kho.viec_truoc(i) is None
    kho.huy(i)
    assert kho.quay_lai(i) == "dang_nghi"


def test_huy_thi_tra_lai_ngay_phep(kho):
    i = don(kho, sau=3)
    nam = (HN + timedelta(3)).year
    con = kho.phep_nam(kho.quan_nhan(1), nam)["con"]
    kho.huy(i)
    assert kho.phep_nam(kho.quan_nhan(1), nam)["con"] == con + 5


def test_don_chua_duyet_tu_ban_cu(kho):
    i = don(kho)
    with kho.giao_dich() as kn:
        kn.execute("UPDATE don_nghi SET trang_thai = 'cho_chi_huy' WHERE id = ?", (i,))
    assert [c.loai for c in kho.tong_quan()["canh_bao"]] == ["don_cu"]
    kho.dong_y(i)
    assert kho.don(i)["trang_thai"] == "da_duyet"


@pytest.mark.parametrize("sua, loi", [
    ({"dai": 0}, "trước ngày đi"), ({"dai": 21}, "chỉ còn"), ({"dai": 200}, "quá dài"), ({"loai": "dac_biet", "dai": 11}, "không quá 10"),
    ({"dai": 1, "gio_di": "17:00", "gio_ve": "07:00"}, "Giờ về"), ({"ngay_duong": 5}, "đi đường")])
def test_don_khong_hop_le(kho, sua, loi):
    with pytest.raises(ValueError, match=loi):
        don(kho, **sua)
    assert not kho.cac_don()


def test_trung_ngay_va_nhac_het_chi_huy(kho):
    don(kho)
    with pytest.raises(ValueError, match="trùng ngày"):
        don(kho, 1, "tranh_thu", 6, 2)
    nx = kho.xem_truoc({"quan_nhan_id": 2, "loai": "tranh_thu", "tu_ngay": HN + timedelta(6), "den_ngay": HN + timedelta(7)})
    assert any("không còn chỉ huy" in n.chu for n in nx)


def test_ve_som_chi_tinh_ngay_da_nghi(kho):
    i = don(kho, sau=-9, dai=12)
    kho.ghi_ve(i, datetime.now() - timedelta(5))
    nam = (HN - timedelta(9)).year
    assert kho.phep_nam(kho.quan_nhan(1), nam)["da_dung"] == 5
    with pytest.raises(ValueError):
        kho.ghi_ve(don(kho, 2, sau=-2), datetime.now() + timedelta(1))


def test_qua_han(kho):
    i = don(kho, 3, "tranh_thu", -1, 3)
    with kho.giao_dich() as kn:
        kn.execute("UPDATE don_nghi SET den_ngay = ? WHERE id = ?", (str(HN - timedelta(1)), i))
    assert [(c.loai, c.don["id"]) for c in kho.tong_quan()["canh_bao"]] == [("qua_han", i)]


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
    assert k.la_mau and 25 <= tq["quan_so"] <= 40 and tq["vang"]
    assert {"qua_han", "sap_ve", "quan_so", "sap_di"} <= {c.loai for c in tq["canh_bao"]}
    k.dong()


def test_du_lieu_mau_doi_ngay_giu_viec_da_thu():
    from dangkynghiphep.du_lieu.so_mau import mo_so
    k = mo_so("mau", bay_gio=datetime(2027, 1, 4, 8))
    i = k.cac_don(("da_duyet",))[0]
    k.huy(i["id"], luc=datetime(2027, 1, 4, 9))
    k.dong()
    k = mo_so("mau", bay_gio=datetime(2027, 1, 14, 8))
    assert k.don(i["id"])["trang_thai"] == "da_huy"
    assert date.fromisoformat(k.don(i["id"])["tu_ngay"]) - date.fromisoformat(i["tu_ngay"]) == timedelta(10)
    k.dong()


def test_sao_luu_khoi_phuc(kho, mau, thu_muc):
    from dangkynghiphep.du_lieu import sao_luu
    don(kho)
    ban = sao_luu.sao_luu(kho, thu_muc / "ban.db")
    kho.huy(1)
    cu = sao_luu.khoi_phuc(kho, ban)
    assert cu.exists() and kho.don(1)["trang_thai"] == "da_duyet"
    with pytest.raises(ValueError, match="Không trộn"):
        sao_luu.khoi_phuc(mau, ban)
    (thu_muc / "la.db").write_text("không phải sổ", encoding="utf-8")
    with pytest.raises(ValueError, match="không phải bản sao lưu"):
        sao_luu.khoi_phuc(kho, thu_muc / "la.db")
