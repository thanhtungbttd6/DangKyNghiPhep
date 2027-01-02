"""Màn Tổng quan: nhìn một lần biết ai đang nghỉ, ai hết hạn, việc gì cần chú ý."""

from __future__ import annotations

from datetime import datetime, timedelta

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QFrame, QHBoxLayout, QSizePolicy, QVBoxLayout

from dangkynghiphep.giao_dien.chu_de import TONG, M
from dangkynghiphep.giao_dien.do_hoa import CHU_GIAI_LOAI, BangHieu, ChuGiai, LichNghi, VongQuanSo
from dangkynghiphep.giao_dien.don_nghi import ChiTietDon, ghi_ve
from dangkynghiphep.giao_dien.man_hinh.canh_bao import DongCanhBao, mo_canh_bao
from dangkynghiphep.giao_dien.man_hinh.co_so import ManHinh, chip_hinh, don_sach, nhan
from dangkynghiphep.giao_dien.thanh_phan import The, nut
from dangkynghiphep.nghiep_vu import danh_muc
from dangkynghiphep.nghiep_vu.canh_bao import so_gap
from dangkynghiphep.nghiep_vu.thoi_gian import viet_thu

DAM = QFont.Weight.DemiBold


class ManHinhTongQuan(ManHinh):
    def __init__(self, kho):
        super().__init__(kho)
        self.tieu_de.hide()
        self.bang_hieu = BangHieu()
        h = QHBoxLayout(self.bang_hieu)
        h.setContentsMargins(30, 0, 30, 24)
        h.setSpacing(10)
        for chu, kieu, ten, den in (("Nhập đợt nghỉ", "", "calendar-plus", "dang_ky"), ("Xem cảnh báo", "", "bell", "canh_bao")):
            b = nut(chu, kieu, ten)
            b.setMinimumHeight(42)
            b.clicked.connect(lambda _=False, m=den: self.di_toi.emit(m, None))
            h.addWidget(b, 0, Qt.AlignmentFlag.AlignBottom)
        h.addStretch(1)
        self.than.addWidget(self.bang_hieu)

        hang1 = QHBoxLayout()
        hang1.setSpacing(16)
        t = The("Quân số hôm nay")
        t.setFixedWidth(410)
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
        self.the_viec = The("Cần chú ý")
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
        h.addWidget(ChuGiai(CHU_GIAI_LOAI))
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
        vang, gap = len(tq["vang"]), so_gap(tq["canh_bao"])
        self.bang_hieu.dat(
            f"Chào buổi {buoi}, {viet_thu(hom_nay)}", self.kho.cai_dat.ten_don_vi,
            "Hãy bắt đầu ở màn Quân nhân." if not tq["quan_so"] else
            f"{vang} đồng chí đang nghỉ" + (f", {gap} đồng chí đã hoặc sắp hết hạn." if gap else ".") if vang else "Toàn đơn vị có mặt.")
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
        self._viec(tq["canh_bao"])
        self.lich.dat(self.kho.cac_don(danh_muc.CON_HIEU_LUC, tu=hom_nay - timedelta(3), den=hom_nay + timedelta(10)),
                      hom_nay - timedelta(3), 14, hom_nay)

    def _viec(self, ds: list) -> None:
        don_sach(self.viec)
        for c in ds[:5]:
            w = DongCanhBao(c, True)
            w.mo.connect(lambda x: mo_canh_bao(self, x))
            w.ve.connect(self._ve)
            self.viec.addWidget(w)
        if len(ds) > 5:
            b = nut(f"Xem thêm {len(ds) - 5} việc", "nhe", "bell")
            b.clicked.connect(lambda: self.di_toi.emit("canh_bao", None))
            self.viec.addWidget(b, 0, Qt.AlignmentFlag.AlignLeft)
        if not ds:
            self.viec.addSpacing(30)
            self.viec.addWidget(chip_hinh("circle-check", "xanh", 52), 0, Qt.AlignmentFlag.AlignHCenter)
            self.viec.addWidget(nhan("Không có gì cần chú ý.", 14, mau=M.CHU_PHU), 0, Qt.AlignmentFlag.AlignHCenter)

    def _ve(self, c) -> None:
        if ghi_ve(self, self.kho, c.don):
            self.lam_moi()
            self.da_doi.emit()

    def mo_don(self, don_id: int) -> None:
        hop = ChiTietDon(self, self.kho, don_id)
        hop.da_doi.connect(self.da_doi)
        hop.sua.connect(lambda i: self.di_toi.emit("sua", i))
        hop.exec()
        self.lam_moi()
