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
CACH_DANG_KY = {"may": "Trên máy tính", "qr": "Quét thẻ QR", "dien_thoai": "Bằng điện thoại"}

# trạng thái đơn: (nhãn, tông màu, biểu tượng)
TRANG_THAI = {
    "cho_don_vi": ("Chờ đại đội", "ho_phach", "hourglass"),
    "cho_chi_huy": ("Chờ tiểu đoàn", "ho_phach", "hourglass"),
    "cho_cap_tren": ("Chờ cấp trên", "ho_phach", "send"),
    "da_duyet": ("Đã duyệt", "lam", "circle-check"),
    "dang_nghi": ("Đang nghỉ", "ngoc", "luggage"),
    "da_ve": ("Đã về đơn vị", "xanh", "house"),
    "khong_duyet": ("Không duyệt", "do", "circle-x"),
    "da_huy": ("Đã huỷ", "xam", "ban"),
}
CHO_DUYET = ("cho_don_vi", "cho_chi_huy", "cho_cap_tren")
DUOC_NGHI = ("da_duyet", "dang_nghi", "da_ve")       # được tính vào thống kê, số ngày phép đã dùng
CON_HIEU_LUC = CHO_DUYET + DUOC_NGHI

HANH_DONG = {
    "dang_ky": "Đăng ký", "dong_y": "Đồng ý", "khong_duyet": "Không duyệt", "di": "Rời đơn vị",
    "ve": "Trở về đơn vị", "huy": "Huỷ đơn", "quay_lai": "Quay lại bước trước",
}

_CHI_HUY = ("tieu doan truong", "pho tieu doan truong", "chinh tri vien", "dai doi truong", "pho dai doi truong")


def la_chi_huy(chuc_vu: str) -> bool:
    """Chỉ huy tiểu đoàn, đại đội (trưởng, phó, chính trị viên): không để vắng hết cùng lúc."""
    return khoa_so_khop(chuc_vu).startswith(_CHI_HUY)


def ten_trang_thai(ma: str, cap: str = "tieu_doan") -> str:
    """Đại đội dùng riêng phần mềm thì bước duyệt của chỉ huy là đại đội."""
    if cap == "dai_doi" and ma == "cho_chi_huy":
        return "Chờ đại đội"
    return TRANG_THAI[ma][0]
