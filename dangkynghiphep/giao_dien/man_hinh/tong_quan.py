"""Màn Tổng quan: nhìn một lần biết ai đang nghỉ, ai sắp đi, ai quá hạn, đơn nào đang chờ."""

from __future__ import annotations

from datetime import date, datetime, timedelta

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QFrame, QHBoxLayout, QSizePolicy, QVBoxLayout, QWidget

from dangkynghiphep.giao_dien.chu_de import TONG, M
from dangkynghiphep.giao_dien.do_hoa import CHU_GIAI_LOAI, BangHieu, ChuGiai, LichNghi, VongQuanSo
from dangkynghiphep.giao_dien.don_nghi import ChiTietDon, DongDon
from dangkynghiphep.giao_dien.man_hinh.co_so import ManHinh, chip_hinh, don_sach, nhan
from dangkynghiphep.giao_dien.thanh_phan import The, nut
from dangkynghiphep.nghiep_vu import danh_muc
from dangkynghiphep.nghiep_vu.thoi_gian import cach_hom_nay, viet, viet_thu

DAM = QFont.Weight.DemiBold


class ManHinhTongQuan(ManHinh):
    def __init__(self, kho):
        super().__init__(kho)
        self.tieu_de.hide()
        self.bang_hieu = BangHieu()
        h = QHBoxLayout(self.bang_hieu)
        h.setContentsMargins(30, 0, 30, 24)
        h.setSpacing(10)
        for chu, kieu, ten, den in (("Đăng ký nghỉ", "", "calendar-plus", "dang_ky"), ("Quét mã QR", "", "scan-qr-code", "quet_ma")):
            b = nut(chu, kieu, ten)
            b.setMinimumHeight(42)
            b.clicked.connect(lambda _=False, m=den: self.di_toi.emit(m, None))
            h.addWidget(b, 0, Qt.AlignmentFlag.AlignBottom)
        h.addStretch(1)
        self.than.addWidget(self.bang_hieu)

        hang1 = QHBoxLayout()
        hang1.setSpacing(16)
        t = The("Quân số hôm nay")
        t.setFixedWidth(430)
        h = QHBoxLayout()
        h.setSpacing(22)
        self.vong = VongQuanSo()
        h.addWidget(self.vong, 0, Qt.AlignmentFlag.AlignTop)
        self.don_vi = QVBoxLayout()
        self.don_vi.setSpacing(9)
        h.addLayout(self.don_vi, 1)
        t.noi_dung.addLayout(h)
        h = QHBoxLayout()
        h.setSpacing(12)
        self.so_vang = {}
        for ma, ten, tong in (("phep", "đang nghỉ phép", "lam"), ("tranh_thu", "đang tranh thủ", "ngoc")):
            o = QFrame()
            o.setObjectName("oVang")
            o.setStyleSheet(f"QFrame#oVang {{ background: {TONG[tong][0]}; border: none; border-radius: 12px; }}")
            c = QVBoxLayout(o)
            c.setContentsMargins(14, 9, 14, 10)
            c.setSpacing(0)
            self.so_vang[ma] = nhan("0", 24, QFont.Weight.ExtraBold, TONG[tong][1])
            c.addWidget(self.so_vang[ma])
            c.addWidget(nhan(ten, 13, mau=TONG[tong][1]))
            h.addWidget(o, 1)
        t.noi_dung.addStretch(1)
        t.noi_dung.addLayout(h)
        hang1.addWidget(t)
        self.the_viec = The("Việc cần làm")
        self.the_viec.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.viec = QVBoxLayout()
        self.viec.setSpacing(2)
        self.the_viec.noi_dung.addLayout(self.viec)
        self.the_viec.noi_dung.addStretch(1)
        hang1.addWidget(self.the_viec, 1)
        self.than.addLayout(hang1)

        t = The()
        h = QHBoxLayout()
        h.addWidget(nhan("Lịch nghỉ hai tuần", 15, DAM), 1)
        h.addWidget(ChuGiai([*CHU_GIAI_LOAI, ("Chờ duyệt", M.CHU_MO, True)]))
        t.noi_dung.addLayout(h)
        self.lich = LichNghi("Hai tuần này chưa có đồng chí nào nghỉ.")
        self.lich.bam.connect(self.mo_don)
        t.noi_dung.addWidget(self.lich)
        self.than.addWidget(t)
        self.than.addStretch(1)

    def lam_moi(self) -> None:
        bay_gio = datetime.now()
        hom_nay = bay_gio.date()
        tq = self.kho.tong_quan(bay_gio)
        buoi = "sáng" if bay_gio.hour < 11 else "trưa" if bay_gio.hour < 14 else "chiều" if bay_gio.hour < 18 else "tối"
        vang, cho = len(tq["vang"]), len(tq["cho_duyet"])
        self.bang_hieu.dat(
            f"Chào buổi {buoi}, {viet_thu(hom_nay)}", self.kho.cai_dat.ten_don_vi,
            "Hãy bắt đầu ở màn Quân nhân." if not tq["quan_so"] else
            f"{vang} đồng chí đang nghỉ, {cho} đơn chờ duyệt." if vang or cho else "Toàn đơn vị có mặt, không có đơn chờ duyệt.")
        self.vong.dat(tq["co_mat"], tq["quan_so"])
        tt = sum(d["loai"] == "tranh_thu" for d in tq["vang"])
        self.so_vang["tranh_thu"].setText(str(tt))
        self.so_vang["phep"].setText(str(vang - tt))
        don_sach(self.don_vi)
        for v in tq["don_vi"]:
            h = QHBoxLayout()
            h.addWidget(nhan(v["ten"], 13.5), 1)
            h.addWidget(nhan(f"vắng {v['vang']}" if v["vang"] else "đủ", 13.5, DAM, M.HO_PHACH if v["vang"] else M.XANH))
            self.don_vi.addLayout(h)
        self.don_vi.addStretch(1)
        self._viec(tq, hom_nay)
        self.lich.dat(self.kho.cac_don(danh_muc.CON_HIEU_LUC, tu=hom_nay - timedelta(3), den=hom_nay + timedelta(10)),
                      hom_nay - timedelta(3), 14, hom_nay)

    def _viec(self, tq: dict, hom_nay: date) -> None:
        don_sach(self.viec)
        dong: list[QWidget] = []
        for d in tq["qua_han"]:
            dong.append(DongDon(d, self.kho, f"{d['don_vi']}. Hẹn về {d['gio_ve']} {viet(d['den_ngay'], False)}"))
        if tq["cho_duyet"]:
            b = nut("Mở xét duyệt", "", "clipboard-check")
            b.clicked.connect(lambda: self.di_toi.emit("xet_duyet", None))
            w = QWidget()
            h = QHBoxLayout(w)
            h.setContentsMargins(8, 8, 8, 8)
            h.setSpacing(12)
            h.addWidget(chip_hinh("hourglass", "ho_phach"))
            h.addWidget(nhan(f"{len(tq['cho_duyet'])} đơn đang chờ duyệt", 14, DAM), 1)
            h.addWidget(b)
            dong.append(w)
        for d in tq["sap_ve"]:
            dong.append(DongDon(d, self.kho, f"{d['don_vi']}. Về {cach_hom_nay(d['den_ngay'], hom_nay)}, {d['gio_ve']}"))
        for d in tq["sap_di"]:
            dong.append(DongDon(d, self.kho, f"{d['don_vi']}. Đi {cach_hom_nay(d['tu_ngay'], hom_nay)}, {d['gio_di']}"))
        for w in dong[:5]:
            if isinstance(w, DongDon):
                w.bam.connect(self.mo_don)
            self.viec.addWidget(w)
        if len(dong) > 5:
            self.viec.addWidget(nhan(f"Còn {len(dong) - 5} việc nữa trong Sổ theo dõi.", 13, mau=M.CHU_PHU))
        if not dong:
            self.viec.addSpacing(30)
            self.viec.addWidget(chip_hinh("circle-check", "xanh", 52), 0, Qt.AlignmentFlag.AlignHCenter)
            self.viec.addWidget(nhan("Không có việc nào cần xử lý.", 14, mau=M.CHU_PHU), 0, Qt.AlignmentFlag.AlignHCenter)

    def mo_don(self, don_id: int) -> None:
        hop = ChiTietDon(self, self.kho, don_id)
        hop.da_doi.connect(self.da_doi)
        hop.exec()
        self.lam_moi()
