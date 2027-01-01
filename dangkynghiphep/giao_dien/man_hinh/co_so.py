"""Phần dùng chung của các màn hình: khung cuộn, ô nhập có nhãn, ảnh chữ cái tên, hỏi mã PIN."""

from __future__ import annotations

import time
from datetime import date

from PySide6.QtCore import QDate, QLocale, Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QComboBox, QDateEdit, QFrame, QHBoxLayout, QLabel, QLineEdit, QScrollArea, QVBoxLayout, QWidget,
)

from dangkynghiphep.du_lieu.kho import Kho
from dangkynghiphep.giao_dien import bieu_tuong
from dangkynghiphep.giao_dien.chu_de import TONG, M, phong
from dangkynghiphep.giao_dien.hop_thoai import HopThoai
from dangkynghiphep.giao_dien.thanh_phan import TieuDeTrang, nut


class ManHinh(QWidget):
    """Một màn hình: tiêu đề + vùng nội dung cuộn được (``self.than``). ``self.ben``: cột phải đứng yên (nếu cần)."""

    TIEU_DE = ""
    MO_TA = ""
    da_doi = Signal()               # dữ liệu vừa thay đổi
    di_toi = Signal(str, object)    # mở màn khác: (mã màn, dữ liệu kèm theo)

    def __init__(self, kho: Kho, parent: QWidget | None = None, rong_ben: int = 0):
        super().__init__(parent)
        self.kho = kho
        ngoai = QHBoxLayout(self)
        ngoai.setContentsMargins(0, 0, 0, 0)
        ngoai.setSpacing(0)
        trong, self.than = self._vung_cuon(ngoai, 1)
        self.than.setContentsMargins(32, 26, 32 if not rong_ben else 20, 28)
        self.tieu_de = TieuDeTrang(self.TIEU_DE, self.MO_TA)
        self.than.addWidget(self.tieu_de)
        if rong_ben:
            cot, self.ben = self._vung_cuon(ngoai, 0)
            cot.setFixedWidth(rong_ben)
            self.ben.setContentsMargins(0, 26, 24, 28)

    @staticmethod
    def _vung_cuon(ngoai: QHBoxLayout, gian: int) -> tuple[QScrollArea, QVBoxLayout]:
        cuon = QScrollArea()
        cuon.setWidgetResizable(True)
        cuon.setFrameShape(QFrame.Shape.NoFrame)
        cuon.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        trong = QWidget()
        cuon.setWidget(trong)
        cot = QVBoxLayout(trong)
        cot.setSpacing(16)
        ngoai.addWidget(cuon, gian)
        return cuon, cot

    def lam_moi(self) -> None:
        """Nạp lại dữ liệu khi màn được mở."""


def nhan(chu: str = "", co: float = 14, dam: QFont.Weight = QFont.Weight.Medium, mau: str = M.CHU, xuong_dong=False) -> QLabel:
    n = QLabel(chu)
    n.setTextFormat(Qt.TextFormat.PlainText)
    n.setFont(phong(co, dam))
    n.setStyleSheet(f"color: {mau}; border: none;")
    n.setWordWrap(xuong_dong)
    n.setMinimumWidth(1)        # cửa sổ hẹp: chữ nhường chỗ, không đẩy vỡ khung
    return n


def truong(ten: str, o: QWidget, goi_y: str = "") -> QWidget:
    """Ô nhập có tên ở trên, dòng giải thích nhỏ ở dưới."""
    w = QWidget()
    cot = QVBoxLayout(w)
    cot.setContentsMargins(0, 0, 0, 0)
    cot.setSpacing(5)
    n = nhan(ten, 13, QFont.Weight.DemiBold)
    n.setBuddy(o)
    o.setAccessibleName(ten)
    o.setMinimumWidth(64)
    cot.addWidget(n)
    cot.addWidget(o)
    if goi_y:
        cot.addWidget(nhan(goi_y, 12, mau=M.CHU_PHU, xuong_dong=True))
    return w


def hang(*w, gian: int = 12) -> QHBoxLayout:
    h = QHBoxLayout()
    h.setSpacing(gian)
    for x in w:
        h.addWidget(x, 1, Qt.AlignmentFlag.AlignTop)
    return h


def o_chu(goi_y: str = "", gia_tri: str = "") -> QLineEdit:
    o = QLineEdit(gia_tri)
    o.setPlaceholderText(goi_y)
    o.setFont(phong(14))
    return o


def o_chon(ds: list[tuple[str, object]] | list[str], sua_duoc: bool = False) -> QComboBox:
    o = QComboBox()
    o.setFont(phong(14))
    for x in ds:
        o.addItem(*(x if isinstance(x, tuple) else (x, x)))
    if sua_duoc:
        o.setEditable(True)
        o.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
    return o


def o_ngay(d: date) -> QDateEdit:
    o = QDateEdit(QDate(d.year, d.month, d.day))
    o.setFont(phong(14, QFont.Weight.DemiBold))
    o.setDisplayFormat("dd/MM/yyyy")
    o.setCalendarPopup(True)
    o.setLocale(QLocale(QLocale.Language.Vietnamese))
    lich = o.calendarWidget()
    lich.setLocale(QLocale(QLocale.Language.Vietnamese))
    lich.setFirstDayOfWeek(Qt.DayOfWeek.Monday)
    lich.setVerticalHeaderFormat(lich.VerticalHeaderFormat.NoVerticalHeader)
    lich.setMinimumSize(330, 250)
    return o


def doc_ngay(o: QDateEdit) -> date:
    return o.date().toPython()


def dat_ngay(o: QDateEdit, d: date) -> None:
    o.setDate(QDate(d.year, d.month, d.day))


def chip_hinh(ten: str, tong: str = "lam", co: int = 40) -> QLabel:
    nen, mau = TONG[tong]
    c = QLabel()
    c.setFixedSize(co, co)
    c.setAlignment(Qt.AlignmentFlag.AlignCenter)
    c.setPixmap(bieu_tuong.anh(ten, mau, co // 2))
    c.setStyleSheet(f"background: {nen}; border-radius: {co // 3}px; border: none;")
    return c


def chu_cai(ho_ten: str, co: int = 44, tong: str = "lam") -> QLabel:
    """Ô tròn mang chữ cái đầu của tên, thay cho ảnh."""
    nen, mau = TONG[tong]
    tu = ho_ten.split()
    c = QLabel("".join(t[0] for t in (tu[:1] + tu[-1:] if len(tu) > 1 else tu)).upper())
    c.setFixedSize(co, co)
    c.setAlignment(Qt.AlignmentFlag.AlignCenter)
    c.setFont(phong(co * 0.36, QFont.Weight.Bold))
    c.setStyleSheet(f"background: {nen}; color: {mau}; border-radius: {co // 2}px; border: none;")
    return c


def don_sach(bo_cuc) -> None:
    """Gỡ mọi thứ trong một layout để dựng lại."""
    while bo_cuc.count():
        m = bo_cuc.takeAt(0)
        if m.widget():
            m.widget().hide()
            m.widget().deleteLater()
        elif m.layout():
            don_sach(m.layout())
            m.layout().deleteLater()


_PIN_GIU = 300      # giây: nhập đúng một lần dùng được trong 5 phút
_mo_khoa: dict[int, float] = {}


def qua_pin(cha: QWidget, kho: Kho) -> bool:
    """Việc của chỉ huy (duyệt đơn, đổi cài đặt): hỏi mã PIN nếu đơn vị có đặt. Trả False nếu không qua."""
    if not kho.co_pin() or time.monotonic() - _mo_khoa.get(id(kho), -_PIN_GIU) < _PIN_GIU:
        return True
    hop = HopThoai(cha, "Mã PIN của chỉ huy", "lock", rong=380)
    o = o_chu("Nhập mã PIN")
    o.setEchoMode(QLineEdit.EchoMode.Password)
    hop.than.addWidget(nhan("Việc này dành cho chỉ huy. Hãy nhập mã PIN để tiếp tục.", mau=M.CHU_PHU, xuong_dong=True))
    hop.than.addWidget(o)
    loi = nhan("", 13, mau=M.DO)
    hop.than.addWidget(loi)
    hop.them_nut(nut("Thôi", "nhe")).clicked.connect(hop.reject)
    b = hop.them_nut(nut("Tiếp tục", "chinh"))

    def thu():
        if kho.dung_pin(o.text()):
            _mo_khoa[id(kho)] = time.monotonic()
            hop.accept()
        else:
            loi.setText("Mã PIN chưa đúng.")
            o.selectAll()
    b.clicked.connect(thu)
    b.setDefault(True)
    o.setFocus()
    return bool(hop.exec())


def quen_pin() -> None:
    _mo_khoa.clear()
