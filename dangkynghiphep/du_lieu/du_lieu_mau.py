"""Dữ liệu mẫu để xem thử: một tiểu đoàn giả định, 33 quân nhân và khoảng 50 đơn nghỉ trong một năm gần đây.

Mọi tên, số điện thoại, địa chỉ đều là giả, tạo cố định (không ngẫu nhiên mỗi lần) và tính theo ngày hôm nay.
"""

from __future__ import annotations

import random
from datetime import date, datetime, time, timedelta

from dangkynghiphep.nghiep_vu import danh_muc

_HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi", "Đỗ", "Ngô", "Dương", "Phan"]
_DEM = ["Văn", "Đức", "Quang", "Minh", "Hữu", "Xuân", "Tiến", "Thanh", "Công", "Duy"]
_TEN = ["An", "Bình", "Cường", "Dũng", "Đạt", "Giang", "Hải", "Hiếu", "Hùng", "Khánh", "Kiên", "Lâm", "Long", "Mạnh",
        "Nam", "Nghĩa", "Phong", "Phúc", "Quân", "Quyết", "Sơn", "Tâm", "Thắng", "Thành", "Toàn", "Trung", "Tuấn",
        "Tùng", "Việt", "Vinh", "Hoà", "Lực", "Chiến"]
_QUE = [("Thái Bình", 0), ("Nam Định", 0), ("Nghệ An", 5), ("Thanh Hoá", 0), ("Hà Tĩnh", 5), ("Phú Thọ", 0),
        ("Hải Dương", 0), ("Quảng Bình", 10), ("Ninh Bình", 0), ("Bắc Giang", 0), ("Hà Nam", 0), ("Tuyên Quang", 0)]

_BO = [("Tiểu đoàn trưởng", "Trung tá", 24), ("Chính trị viên tiểu đoàn", "Trung tá", 23),
       ("Phó tiểu đoàn trưởng", "Thiếu tá", 18), ("Chính trị viên phó tiểu đoàn", "Thiếu tá", 17),
       ("Trợ lý tác huấn", "Đại uý", 11), ("Nhân viên quân y", "Thiếu tá", 26), ("Nhân viên tài chính", "Đại uý", 15)]
_DAI_DOI = [("Đại đội trưởng", "Đại uý", 12), ("Chính trị viên đại đội", "Đại uý", 11), ("Phó đại đội trưởng", "Thượng uý", 8),
            ("Trung đội trưởng", "Trung uý", 5), ("Trung đội trưởng", "Thiếu uý", 4), ("Nhân viên quân khí", "Thượng uý", 13),
            ("Quản lý bếp ăn", "Đại uý", 16)]
_THONG_TIN = [("Trung đội trưởng", "Thượng uý", 7), ("Nhân viên thông tin", "Đại uý", 19), ("Nhân viên thông tin", "Trung uý", 9),
              ("Lái xe", "Thiếu tá", 25), ("Thợ sửa chữa", "Thượng uý", 12)]


def nap(kho, bay_gio: datetime) -> None:
    rd = random.Random(2027)
    hom_nay = bay_gio.date()
    kho.dat_thong_tin(ten_don_vi="Tiểu đoàn 1", cap_tren="Trung đoàn X", dia_danh="Hà Nội")
    dv = [kho.luu_don_vi("Tiểu đoàn bộ", "dbộ", False)]
    dv += [kho.luu_don_vi(f"Đại đội {i}", f"c{i}", True) for i in (1, 2, 3)]
    dv.append(kho.luu_don_vi("Trung đội Thông tin", "bTT", False))
    ten = rd.sample(_TEN, len(_TEN))
    qn: dict[tuple[int, int], dict] = {}
    for v, (don_vi_id, bien_che) in enumerate(zip(dv, (_BO, _DAI_DOI, _DAI_DOI, _DAI_DOI, _THONG_TIN))):
        for i, (chuc_vu, cap_bac, nam) in enumerate(bien_che):
            que, cong = rd.choice(_QUE)
            nam_nn = hom_nay.year - nam - (v % 2)
            so = len(qn)
            qid = kho.luu_quan_nhan({
                "ho_ten": f"{_HO[so * 5 % len(_HO)]} {_DEM[so * 3 % len(_DEM)]} {ten[so]}",
                "loai": "qncn" if chuc_vu.startswith(("Nhân viên", "Quản lý", "Lái", "Thợ")) else "si_quan",
                "cap_bac": cap_bac, "chuc_vu": chuc_vu, "don_vi_id": don_vi_id, "nam_sinh": nam_nn - 19,
                "nhap_ngu": f"{nam_nn}-{rd.choice((2, 9)):02d}", "que_quan": que, "cong_them": cong,
                "so_dien_thoai": f"0900{rd.randrange(10 ** 6):06d}"})
            qn[v, i] = kho.quan_nhan(qid)

    def don(ai, loai, tu, so_ngay, den_buoc="da_ve", gio=("07:00", "17:00"), ly_do=None, cach="may", truoc=6, tre=0, duong=0):
        """Một đơn đi hết các bước tới ``den_buoc``. ``tre``: về muộn bao nhiêu giờ; ``duong``: ngày đi đường."""
        q = qn[ai]
        tu = tu if isinstance(tu, date) else hom_nay + timedelta(tu)
        den = tu + timedelta(so_ngay - 1)
        luc = min(datetime.combine(tu - timedelta(truoc), time(8, rd.randrange(60))), bay_gio - timedelta(hours=rd.randrange(2, 30)))
        try:
            i = kho.dang_ky({"quan_nhan_id": q["id"], "loai": loai, "tu_ngay": tu, "den_ngay": den, "gio_di": gio[0],
                             "gio_ve": gio[1], "noi_nghi": q["que_quan"], "ngay_duong": duong,
                             "ly_do": ly_do or rd.choice(danh_muc.LY_DO_GOI_Y[loai]),
                             "phuong_tien": rd.choice(danh_muc.PHUONG_TIEN[:3]), "so_dien_thoai": q["so_dien_thoai"],
                             "cach_dang_ky": cach}, luc=luc)
        except ValueError:          # lịch sử tạo tự động có thể trùng ngày: bỏ qua lượt đó
            return
        if den_buoc == "khong_duyet":
            kho.khong_duyet(i, "Trùng thời gian diễn tập, đề nghị lùi sang tuần sau", "Chỉ huy đại đội", luc + timedelta(hours=3))
            return
        while (tt := kho.don(i)["trang_thai"]) in danh_muc.CHO_DUYET and tt != den_buoc:
            luc = min(luc + timedelta(hours=5), bay_gio)
            nguoi = {"cho_don_vi": "Chỉ huy đại đội", "cho_chi_huy": "Chỉ huy tiểu đoàn", "cho_cap_tren": "Trung đoàn"}[tt]
            kho.dong_y(i, nguoi, luc=luc)
        if den_buoc in ("dang_nghi", "da_ve"):
            kho.ghi_di(i, min(datetime.combine(tu, time.fromisoformat(gio[0])) + timedelta(minutes=10), bay_gio))
        if den_buoc == "da_ve":
            ve = datetime.combine(den, time.fromisoformat(gio[1])) + timedelta(minutes=-25, hours=tre)
            kho.ghi_ve(i, min(ve, bay_gio))

    # Lịch sử các tháng trước: mỗi tháng vài lượt phép, vài lượt tranh thủ cuối tuần
    nguoi = list(qn)
    rd.shuffle(nguoi)
    for thang in range(11, 0, -1):
        goc = hom_nay - timedelta(thang * 30)
        for k in range(2 if thang % 3 else 3):
            ai = nguoi[(thang * 3 + k) % len(nguoi)]
            don(ai, "phep", goc + timedelta(k * 6), rd.choice((7, 8, 10, 12)), duong=rd.choice((0, 0, 1)))
        sau = goc + timedelta((4 - goc.weekday()) % 7)
        for k in range(2):
            don(nguoi[(thang * 5 + k * 7) % len(nguoi)], "tranh_thu", sau, 3, gio=("17:00", "18:00"),
                tre=3 if (thang, k) == (4, 1) else 0)
    don(nguoi[2], "dac_biet", -75, 5, ly_do="Bản thân kết hôn")

    # Hiện tại: người đang nghỉ, sắp đi, đang chờ duyệt ở từng bước
    don((1, 3), "phep", -4, 10, "dang_nghi", duong=1)
    don((2, 5), "phep", -7, 8, "dang_nghi")
    don((0, 4), "tranh_thu", -1, 3, "dang_nghi", gio=("17:00", "18:00"))
    don((3, 1), "tranh_thu", -3, 3, "dang_nghi", gio=("17:00", "18:00"), ly_do="Đưa con đi khám bệnh")
    don((4, 3), "phep", 1, 12, "da_duyet", duong=2)
    thu6 = hom_nay + timedelta((4 - hom_nay.weekday()) % 7)
    thu6 = thu6 if (thu6 - hom_nay).days > 1 else thu6 + timedelta(7)        # cuối tuần sắp tới
    don((1, 6), "tranh_thu", thu6, 3, "da_duyet", gio=("17:00", "18:00"), cach="qr")
    don((1, 0), "phep", 11, 10, "cho_don_vi", ly_do="Thăm gia đình", cach="qr")
    don((2, 0), "tranh_thu", thu6, 3, "cho_don_vi", gio=("17:00", "18:00"), cach="dien_thoai")
    don((3, 3), "tranh_thu", thu6, 3, "cho_chi_huy", gio=("17:00", "18:00"), cach="qr")
    don((4, 1), "phep", 9, 15, "cho_chi_huy", ly_do="Sửa nhà")
    don((2, 3), "phep", 12, 10, "cho_cap_tren", ly_do="Giải quyết việc gia đình")
    don((3, 4), "tranh_thu", thu6, 3, "khong_duyet", gio=("17:00", "18:00"), truoc=2)
