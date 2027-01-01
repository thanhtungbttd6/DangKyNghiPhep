"""Hệ thiết kế "XÁM & LAM COBAN": nền xám sáng, thẻ trắng, điểm nhấn lam coban và ngọc lam.

  * Nền: xám sáng ``NEN``, thẻ trắng ``THE``, chữ xanh đen ``CHU``.
  * ``LAM*`` lam coban – màu nhấn: nút chính, mục đang chọn. Cũng là màu của NGHỈ PHÉP trên lịch, biểu đồ.
  * ``NGOC*`` ngọc lam – màu của NGHỈ TRANH THỦ, nút phụ.
  * ``XANH`` đã xong, ``HO_PHACH`` cần chú ý / đang chờ, ``DO`` quá hạn, từ chối, xoá.
Cặp lam – ngọc đã kiểm tra phân biệt được với người mù màu. Màn hình không viết mã màu tại chỗ, chỉ dùng ``M``.
Phông nhúng (OFL): Be Vietnam Pro cho giao diện, Tinos cho giấy tờ in ra.
"""

from __future__ import annotations

from PySide6.QtGui import QColor, QFont, QFontDatabase

from dangkynghiphep.cau_hinh import thu_muc_tai_nguyen


class Mau:
    NEN = "#EEF1F6"
    THE = "#FFFFFF"
    NEN_PHU = "#F3F5F9"
    NEN_BEN = "#FFFFFF"
    VIEN = "#DFE4EC"
    VIEN_DAM = "#C6CEDA"
    CHU = "#161C2D"
    CHU_PHU = "#55607A"
    CHU_MO = "#8792A8"

    LAM = "#2F4BE0"
    LAM_DAM = "#2238B8"
    LAM_TOI = "#16237A"
    LAM_NHAT = "#E3E8FF"
    LAM_NHAT_2 = "#F1F4FF"
    LAM_VIEN = "#AEBBFA"

    NGOC = "#0FA3A3"
    NGOC_DAM = "#0A6E70"
    NGOC_NHAT = "#DDF4F3"
    NGOC_VUA = "#9EDAD8"

    XANH = "#1F7A4D"
    XANH_NHAT = "#E0F3E8"
    HO_PHACH = "#9A5B00"
    HO_PHACH_NHAT = "#FFF0D2"
    DO = "#C7303E"
    DO_NHAT = "#FDE6E8"
    DO_VIEN = "#F2B9BE"
    DO_DAM = "#A32430"

    @staticmethod
    def q(ma: str, alpha: int = 255) -> QColor:
        c = QColor(ma)
        c.setAlpha(alpha)
        return c


M = Mau

# Bộ màu theo tông dùng chung cho chip, thẻ số, hộp thoại: (nền, chữ / biểu tượng)
TONG = {
    "lam": (M.LAM_NHAT, M.LAM_DAM),
    "ngoc": (M.NGOC_NHAT, M.NGOC_DAM),
    "xanh": (M.XANH_NHAT, M.XANH),
    "ho_phach": (M.HO_PHACH_NHAT, M.HO_PHACH),
    "do": (M.DO_NHAT, M.DO),
    "xam": (M.NEN_PHU, M.CHU_PHU),
}
MAU_LOAI = {"phep": M.LAM, "dac_biet": M.LAM, "tranh_thu": M.NGOC}

PHONG_CHU = "Be Vietnam Pro"
PHONG_GIAY = "Tinos"

BO_GOC = 14
BO_GOC_NHO = 9


def nap_phong_chu() -> None:
    for tep in sorted((thu_muc_tai_nguyen() / "phong_chu").glob("*.ttf")):
        QFontDatabase.addApplicationFont(str(tep))


def phong(co: float = 14, dam: QFont.Weight = QFont.Weight.Medium, ho: str = PHONG_CHU,
          gian: float = 0.0) -> QFont:
    """Chữ thường mặc định đậm vừa (Medium): nét Regular quá mảnh trên màn hình Windows."""
    f = QFont(ho)
    f.setPixelSize(round(co))
    f.setWeight(dam)
    f.setHintingPreference(QFont.HintingPreference.PreferNoHinting)
    if gian:
        f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, gian)
    return f


def phong_tieu_de(co: float = 28) -> QFont:
    return phong(co, QFont.Weight.ExtraBold, gian=-0.3)


def phong_nhan(co: float = 12) -> QFont:
    return phong(co, QFont.Weight.DemiBold)


_BT = (thu_muc_tai_nguyen() / "bieu_tuong").as_posix()

QSS = f"""
* {{ outline: none; }}
QMainWindow, QDialog {{ background: {M.NEN}; }}
QWidget {{ color: {M.CHU}; }}
QLabel {{ background: transparent; }}
QToolTip {{
    background: {M.CHU}; color: {M.THE}; border: none; border-radius: 6px; padding: 5px 9px;
}}

/* ---------- nút ---------- */
QPushButton {{
    background: {M.THE}; color: {M.CHU};
    border: 1px solid {M.VIEN_DAM}; border-radius: {BO_GOC_NHO}px;
    padding: 8px 16px; font-weight: 600;
}}
QPushButton:hover {{ background: {M.LAM_NHAT_2}; border-color: {M.LAM_VIEN}; color: {M.LAM_DAM}; }}
QPushButton:pressed {{ background: {M.LAM_NHAT}; }}
QPushButton:disabled {{ color: {M.CHU_MO}; background: {M.NEN_PHU}; border-color: {M.VIEN}; }}
QPushButton[kieu="chinh"] {{ background: {M.LAM}; color: white; border: 1px solid {M.LAM}; }}
QPushButton[kieu="chinh"]:hover {{ background: {M.LAM_DAM}; border-color: {M.LAM_DAM}; color: white; }}
QPushButton[kieu="phu"] {{ background: {M.NGOC_NHAT}; color: {M.NGOC_DAM}; border: 1px solid {M.NGOC_VUA}; }}
QPushButton[kieu="phu"]:hover {{ background: {M.NGOC_VUA}; color: {M.NGOC_DAM}; }}
QPushButton[kieu="chinh"]:disabled, QPushButton[kieu="phu"]:disabled {{
    color: {M.CHU_MO}; background: {M.NEN_PHU}; border-color: {M.VIEN};
}}
QPushButton[kieu="nhe"] {{ background: transparent; border: 1px solid transparent; color: {M.CHU_PHU}; }}
QPushButton[kieu="nhe"]:hover {{ background: {M.LAM_NHAT_2}; color: {M.LAM_DAM}; }}
QPushButton[kieu="nguy_hiem"] {{ background: {M.DO}; color: white; border: 1px solid {M.DO}; }}
QPushButton[kieu="nguy_hiem"]:hover {{ background: {M.DO_DAM}; border-color: {M.DO_DAM}; color: white; }}
/* nút chỉ có biểu tượng (sửa, xoá, đóng): nền trong, rê chuột nền lam rất nhạt; kiểu xoá rê chuột nền đỏ nhạt */
QPushButton[kieu="bieu_tuong"], QPushButton[kieu="bieu_tuong_xoa"] {{
    background: transparent; border: 1px solid transparent; border-radius: 8px; padding: 0;
}}
QPushButton[kieu="bieu_tuong"]:hover {{ background: {M.LAM_NHAT_2}; border-color: {M.LAM_VIEN}; }}
QPushButton[kieu="bieu_tuong_xoa"]:hover {{ background: {M.DO_NHAT}; border-color: {M.DO_VIEN}; }}

/* nút lọc dạng thẻ (đang chọn: lam) */
QPushButton[kieu="the_loc"] {{ background: transparent; border: 1px solid transparent; color: {M.CHU_PHU}; padding: 7px 11px; }}
QPushButton[kieu="the_loc"]:hover {{ background: {M.LAM_NHAT_2}; color: {M.LAM_DAM}; }}
QPushButton[kieu="the_loc"]:checked {{ background: {M.LAM}; color: white; border-color: {M.LAM}; }}

/* ---------- ô nhập ---------- */
QLineEdit, QDateEdit, QTimeEdit, QSpinBox, QComboBox, QPlainTextEdit, QTextEdit {{
    background: {M.THE};
    border: 1px solid {M.VIEN_DAM}; border-radius: {BO_GOC_NHO}px;
    padding: 7px 10px; min-height: 20px;
    selection-background-color: {M.LAM_NHAT}; selection-color: {M.CHU};
}}
QLineEdit:hover, QDateEdit:hover, QTimeEdit:hover, QSpinBox:hover, QComboBox:hover,
QPlainTextEdit:hover, QTextEdit:hover {{ border-color: {M.LAM_VIEN}; }}
QLineEdit:focus, QDateEdit:focus, QTimeEdit:focus, QSpinBox:focus, QComboBox:focus,
QPlainTextEdit:focus, QTextEdit:focus {{ border: 1px solid {M.LAM}; }}
QLineEdit[loi="true"] {{ border: 1px solid {M.DO}; background: {M.DO_NHAT}; }}
QComboBox::drop-down, QDateEdit::drop-down {{ border: none; width: 28px; }}
QComboBox::down-arrow, QDateEdit::down-arrow {{
    image: url("{_BT}/chevron-down.svg"); width: 14px; height: 14px; margin-right: 8px;
}}
QComboBox QAbstractItemView {{
    background: {M.THE}; border: 1px solid {M.VIEN_DAM}; border-radius: {BO_GOC_NHO}px; padding: 4px;
    selection-background-color: {M.LAM_NHAT}; selection-color: {M.LAM_DAM};
}}
QSpinBox::up-button, QSpinBox::down-button, QTimeEdit::up-button, QTimeEdit::down-button {{
    width: 0; border: none;
}}

/* ---------- tích chọn: lam ---------- */
QCheckBox, QRadioButton {{ spacing: 8px; background: transparent; }}
QCheckBox::indicator, QRadioButton::indicator {{
    width: 16px; height: 16px; border: 1px solid {M.VIEN_DAM}; background: {M.THE};
}}
QCheckBox::indicator {{ border-radius: 5px; }}
QRadioButton::indicator {{ border-radius: 9px; }}
QCheckBox::indicator:hover, QRadioButton::indicator:hover {{ border-color: {M.LAM}; background: {M.LAM_NHAT_2}; }}
QCheckBox::indicator:checked, QRadioButton::indicator:checked {{
    background: {M.LAM}; border: 1px solid {M.LAM};
}}
QCheckBox::indicator:checked {{ image: url("{_BT}/check-lam.svg"); }}
QRadioButton::indicator:checked {{ image: url("{_BT}/cham-lam.svg"); }}

/* ---------- bảng / danh sách ----------
   Ghi rõ phông: Windows gán phông riêng của hệ thống cho bảng, danh sách, ô chọn xổ xuống. */
QAbstractItemView, QHeaderView, QHeaderView::section, QComboBox, QComboBox QAbstractItemView {{
    font-family: "{PHONG_CHU}"; font-size: 14px; font-weight: 500;
}}
QTableView, QTableWidget, QListView, QListWidget, QTreeView, QTreeWidget {{
    background: {M.THE}; border: 1px solid {M.VIEN}; border-radius: {BO_GOC}px;
    gridline-color: transparent; alternate-background-color: {M.NEN_PHU};
    selection-background-color: {M.LAM_NHAT}; selection-color: {M.CHU};
}}
QTableView::item, QTableWidget::item {{ padding: 0 10px; border-bottom: 1px solid {M.NEN_PHU}; }}
QTableView::item:hover, QTableWidget::item:hover, QListView::item:hover, QTreeView::item:hover {{
    background: {M.LAM_NHAT_2};
}}
QTableView::item:selected, QTableWidget::item:selected, QListView::item:selected, QTreeView::item:selected {{
    background: {M.LAM_NHAT}; color: {M.CHU};
}}
QHeaderView {{ background: transparent; border: none; }}
QHeaderView::section {{
    background: {M.NEN_PHU}; color: {M.CHU_PHU};
    font-weight: 600; border: none; border-bottom: 1px solid {M.VIEN};
    padding: 9px 10px;
}}
QHeaderView::section:first {{ border-top-left-radius: {BO_GOC}px; }}
QHeaderView::section:last {{ border-top-right-radius: {BO_GOC}px; }}
QTableCornerButton::section {{ background: {M.NEN_PHU}; border: none; }}

/* ---------- thanh cuộn mảnh ---------- */
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {M.VIEN_DAM}; min-height: 32px; border-radius: 3px; }}
QScrollBar::handle:vertical:hover {{ background: {M.LAM_VIEN}; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: {M.VIEN_DAM}; min-width: 32px; border-radius: 3px; }}
QScrollBar::handle:horizontal:hover {{ background: {M.LAM_VIEN}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: none; }}
QScrollArea {{ background: transparent; border: none; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}

/* ---------- khung dựng sẵn ---------- */
QFrame#the {{ background: {M.THE}; border: 1px solid {M.VIEN}; border-radius: {BO_GOC}px; }}
QFrame#thanhBen {{ background: {M.NEN_BEN}; border: none; border-right: 1px solid {M.VIEN}; }}
QMessageBox {{ background: {M.THE}; }}
QCalendarWidget QWidget {{ background: {M.THE}; alternate-background-color: {M.NEN_PHU}; }}
QCalendarWidget QToolButton {{ color: {M.CHU}; background: {M.THE}; border: none; padding: 6px; font-weight: 600; }}
QCalendarWidget QAbstractItemView {{ border-radius: 0; selection-background-color: {M.LAM}; selection-color: white; }}
"""
