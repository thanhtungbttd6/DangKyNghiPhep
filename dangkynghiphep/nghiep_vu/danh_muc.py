"""Danh mục: mã lưu trong sổ ↔ chữ hiện trên màn hình. Không đổi mã đã lưu, chỉ đổi nhãn."""

from __future__ import annotations

from dangkynghiphep.nghiep_vu.van_ban import khoa_so_khop

LOAI_NGHI = {"phep": "Nghỉ phép", "tranh_thu": "Nghỉ tranh thủ", "dac_biet": "Phép đặc biệt"}
MO_TA_LOAI = {
    "phep": "Trừ vào số ngày phép năm",
    "tranh_thu": "Ngày nghỉ cuối tuần, về gần",
    "dac_biet": "Gia đình có việc lớn, đột xuất. Không trừ phép năm",
}
LY_DO_GOI_Y = {
    "phep": ["Thăm gia đình", "Giải quyết việc gia đình", "Đưa con đi khám bệnh", "Sửa nhà", "Về quê giỗ họ"],
    "tranh_thu": ["Thăm gia đình cuối tuần", "Giải quyết việc riêng", "Đưa con đi khám bệnh", "Dự đám cưới người thân"],
    "dac_biet": ["Bản thân kết hôn", "Con kết hôn", "Người thân ốm nặng, tai nạn", "Gia đình có tang",
                 "Nhà bị thiên tai, hoả hoạn"],
}

LOAI_QUAN_NHAN = {"si_quan": "Sĩ quan", "qncn": "QNCN"}
CAP_BAC = ["Thiếu uý", "Trung uý", "Thượng uý", "Đại uý", "Thiếu tá", "Trung tá", "Thượng tá"]
CHUC_VU_GOI_Y = [
    "Tiểu đoàn trưởng", "Chính trị viên tiểu đoàn", "Phó tiểu đoàn trưởng", "Chính trị viên phó tiểu đoàn",
    "Trợ lý tác huấn", "Trợ lý hậu cần", "Đại đội trưởng", "Chính trị viên đại đội", "Phó đại đội trưởng",
    "Chính trị viên phó đại đội", "Trung đội trưởng", "Nhân viên quân khí", "Nhân viên quân y", "Nhân viên tài chính",
    "Nhân viên thông tin", "Nhân viên doanh trại", "Quản lý bếp ăn", "Thợ sửa chữa", "Lái xe",
]
CONG_THEM = {0: "Không cộng", 5: "Cộng 5 ngày", 10: "Cộng 10 ngày"}

PHUONG_TIEN = ["Xe khách", "Xe máy", "Tàu hoả", "Ô tô cá nhân", "Máy bay"]

# trạng thái đơn: (nhãn, tông màu, biểu tượng)
TRANG_THAI = {
    "cho_don_vi": ("Chưa duyệt", "ho_phach", "hourglass"),
    "cho_chi_huy": ("Chưa duyệt", "ho_phach", "hourglass"),
    "cho_cap_tren": ("Chưa duyệt", "ho_phach", "hourglass"),
    "da_duyet": ("Sắp nghỉ", "lam", "circle-check"),
    "dang_nghi": ("Đang nghỉ", "ngoc", "luggage"),
    "da_ve": ("Đã về đơn vị", "xanh", "house"),
    "khong_duyet": ("Không duyệt", "do", "circle-x"),
    "da_huy": ("Đã huỷ", "xam", "ban"),
}
# Ba trạng thái chờ duyệt chỉ còn ở đơn nhập bằng bản 0.1; đơn mới vào thẳng da_duyet, dang_nghi hoặc da_ve
CHO_DUYET = ("cho_don_vi", "cho_chi_huy", "cho_cap_tren")
DUOC_NGHI = ("da_duyet", "dang_nghi", "da_ve")       # được tính vào thống kê, số ngày phép đã dùng
CON_HIEU_LUC = CHO_DUYET + DUOC_NGHI

HANH_DONG = {
    "dang_ky": "Nhập vào sổ", "sua": "Sửa đợt nghỉ", "dong_y": "Đồng ý", "khong_duyet": "Không duyệt", "di": "Bắt đầu nghỉ",
    "ve": "Trở về đơn vị", "huy": "Huỷ đợt nghỉ", "quay_lai": "Quay lại bước trước",
}

_CHI_HUY = ("tieu doan truong", "pho tieu doan truong", "chinh tri vien", "dai doi truong", "pho dai doi truong")


def la_chi_huy(chuc_vu: str) -> bool:
    """Chỉ huy tiểu đoàn, đại đội (trưởng, phó, chính trị viên): không để vắng hết cùng lúc."""
    return khoa_so_khop(chuc_vu).startswith(_CHI_HUY)
