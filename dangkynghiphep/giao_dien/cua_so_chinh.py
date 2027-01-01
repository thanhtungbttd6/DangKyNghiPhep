"""Cửa sổ chính: thanh điều hướng bên trái, màn hình bên phải."""

from __future__ import annotations

from PySide6.QtCore import QTimer, Qt, Signal
from PySide6.QtGui import QFont, QKeySequence, QShortcut
from PySide6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QLabel, QMainWindow, QStackedWidget, QVBoxLayout, QWidget

from dangkynghiphep import __version__
from dangkynghiphep.cau_hinh import TEN_PHAN_MEM
from dangkynghiphep.du_lieu.kho import Kho
from dangkynghiphep.giao_dien import am_thanh, bieu_tuong, hieu_ung
from dangkynghiphep.giao_dien.chu_de import M, phong
from dangkynghiphep.giao_dien.man_hinh.cai_dat import ManHinhCaiDat
from dangkynghiphep.giao_dien.man_hinh.co_so import nhan
from dangkynghiphep.giao_dien.man_hinh.dang_ky import ManHinhDangKy
from dangkynghiphep.giao_dien.man_hinh.quan_nhan import ManHinhQuanNhan
from dangkynghiphep.giao_dien.man_hinh.quet_ma import ManHinhQuetMa
from dangkynghiphep.giao_dien.man_hinh.so_theo_doi import ManHinhSoTheoDoi
from dangkynghiphep.giao_dien.man_hinh.thong_ke import ManHinhThongKe
from dangkynghiphep.giao_dien.man_hinh.tong_quan import ManHinhTongQuan
from dangkynghiphep.giao_dien.man_hinh.xet_duyet import ManHinhXetDuyet
from dangkynghiphep.giao_dien.thanh_phan import NutBieuTuong, NutDieuHuong

# (mã, nhãn, biểu tượng, lớp). Thêm màn hình mới: thêm một dòng ở đây.
PHAN_HE = [
    ("tong_quan", "Tổng quan", "layout-dashboard", ManHinhTongQuan),
    ("dang_ky", "Đăng ký nghỉ", "calendar-plus", ManHinhDangKy),
    ("xet_duyet", "Xét duyệt", "clipboard-check", ManHinhXetDuyet),
    ("so_theo_doi", "Sổ theo dõi", "notebook-tabs", ManHinhSoTheoDoi),
    ("quet_ma", "Quét mã QR", "scan-qr-code", ManHinhQuetMa),
    ("quan_nhan", "Quân nhân", "users", ManHinhQuanNhan),
    ("thong_ke", "Thống kê", "chart-column", ManHinhThongKe),
    ("cai_dat", "Cài đặt", "settings", ManHinhCaiDat),
]


class CuaSoChinh(QMainWindow):
    doi_so = Signal(str, bool)      # (sổ cần mở: that | mau, tạo lại dữ liệu mẫu)

    def __init__(self, kho: Kho):
        super().__init__()
        self.kho = kho
        am_thanh.dat_bat(kho.lay_thong_tin("am_thanh", "1") == "1")
        self.setMinimumSize(1180, 700)
        self.resize(1440, 900)
        goc = QWidget()
        self.setCentralWidget(goc)
        h = QHBoxLayout(goc)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)
        self.ngan_xep = QStackedWidget()
        self.man_hinh: dict[str, QWidget] = {}
        self.nut: dict[str, NutDieuHuong] = {}
        h.addWidget(self._thanh_ben())
        h.addWidget(self.ngan_xep, 1)
        for man in self.man_hinh.values():
            man.da_doi.connect(self._cap_nhat)
            man.di_toi.connect(self._di_toi)
        self.man_hinh["cai_dat"].da_khoi_phuc.connect(self._cap_nhat)
        self.man_hinh["cai_dat"].tao_lai_mau.connect(lambda: self.doi_so.emit("mau", True))
        self.ma_dang_mo = ""
        self._nhip = QTimer(self, interval=60_000)      # để nguyên màn Tổng quan cả ngày vẫn đúng giờ
        self._nhip.timeout.connect(self._moi_phut)
        self._nhip.start()
        self._cap_nhat()
        self.mo("tong_quan", False)

    def _thanh_ben(self) -> QFrame:
        khung = QFrame()
        khung.setObjectName("thanhBen")
        khung.setFixedWidth(232)
        cot = QVBoxLayout(khung)
        cot.setContentsMargins(14, 20, 14, 14)
        cot.setSpacing(4)
        dau = QHBoxLayout()
        dau.setSpacing(11)
        logo = QLabel()
        logo.setFixedSize(42, 42)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setPixmap(bieu_tuong.anh("luggage", M.THE, 23, net=2))
        logo.setStyleSheet(f"background: {M.LAM}; border-radius: 12px;")
        dau.addWidget(logo)
        c = QVBoxLayout()
        c.setSpacing(0)
        c.addWidget(nhan(TEN_PHAN_MEM, 17, QFont.Weight.ExtraBold))
        self.ten_dv = nhan("", 12.5, mau=M.CHU_PHU)
        c.addWidget(self.ten_dv)
        dau.addLayout(c, 1)
        cot.addLayout(dau)
        cot.addSpacing(20)
        nhom = QButtonGroup(self)
        for so, (ma, ten, hinh, lop) in enumerate(PHAN_HE, 1):
            b = self.nut[ma] = NutDieuHuong(ten, hinh)
            b.setToolTip(f"{ten} (Ctrl+{so})")
            b.clicked.connect(lambda _=False, m=ma: self.mo(m))
            nhom.addButton(b)
            cot.addWidget(b)
            man = self.man_hinh[ma] = lop(self.kho)
            self.ngan_xep.addWidget(man)
            QShortcut(QKeySequence(f"Ctrl+{so}"), self, activated=lambda m=ma: self.mo(m))
        cot.addStretch(1)
        chan = QHBoxLayout()
        chan.setSpacing(2)
        mau = self.kho.la_mau
        n = nhan("Dữ liệu mẫu" if mau else f"Phiên bản {__version__}", 12, mau=M.LAM_DAM if mau else M.CHU_MO)
        n.setFont(phong(12, QFont.Weight.DemiBold))
        chan.addSpacing(6)
        chan.addWidget(n, 1)
        self.nut_so = NutBieuTuong("database", "Chuyển sang dữ liệu thật" if mau else "Xem dữ liệu mẫu")
        self.nut_so.clicked.connect(lambda: self.doi_so.emit("that" if mau else "mau", False))
        chan.addWidget(self.nut_so)
        self.nut_am = NutBieuTuong("volume-2", "")
        self.nut_am.clicked.connect(self._doi_am)
        chan.addWidget(self.nut_am)
        self._ve_am()
        cot.addLayout(chan)
        return khung

    def _ve_am(self) -> None:
        bat = self.kho.lay_thong_tin("am_thanh", "1") == "1"
        self.nut_am.dat_hinh("volume-2" if bat else "volume-x")
        self.nut_am.setToolTip("Tắt âm thanh" if bat else "Bật âm thanh")

    def _doi_am(self) -> None:
        bat = self.kho.lay_thong_tin("am_thanh", "1") != "1"
        self.kho.dat_thong_tin(am_thanh=int(bat))
        am_thanh.dat_bat(bat)
        self._ve_am()
        am_thanh.phat("thong_tin")

    def mo(self, ma: str, hieu_ung_mo: bool = True) -> None:
        man = self.man_hinh[ma]
        self.nut[ma].setChecked(True)
        doi = self.ma_dang_mo != ma
        self.ma_dang_mo = ma
        self.ngan_xep.setCurrentWidget(man)
        man.lam_moi()
        if doi and hieu_ung_mo:
            hieu_ung.hien_dan(man, 180)

    def _di_toi(self, ma: str, kem: object) -> None:
        if ma == "don":
            self.mo("so_theo_doi")
            self.man_hinh["so_theo_doi"].mo_don(kem)
            return
        self.mo(ma)
        if ma == "dang_ky" and kem:
            self.man_hinh[ma].chon(*kem)

    def _cap_nhat(self) -> None:
        self.nut["xet_duyet"].dat_so(self.kho.so_cho_duyet())
        ten = self.kho.cai_dat.ten_don_vi
        self.ten_dv.setText(ten)
        self.setWindowTitle(f"{TEN_PHAN_MEM} – {ten}" + (" (dữ liệu mẫu)" if self.kho.la_mau else ""))

    def _moi_phut(self) -> None:
        self._cap_nhat()
        if self.ma_dang_mo == "tong_quan":
            self.man_hinh["tong_quan"].lam_moi()

    def dong_viec_nen(self) -> None:
        """Tắt camera, trạm điện thoại, đồng hồ trước khi đóng cửa sổ hoặc chuyển sổ."""
        self._nhip.stop()
        self.man_hinh["quet_ma"].dong()

    def closeEvent(self, e):  # noqa: N802
        self.dong_viec_nen()
        super().closeEvent(e)
