"""Màn Xét duyệt: mỗi đơn một thẻ, có sẵn nhận xét của phần mềm, bấm Đồng ý hoặc Không duyệt."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QButtonGroup, QGridLayout, QHBoxLayout, QVBoxLayout

from dangkynghiphep.giao_dien.chu_de import M
from dangkynghiphep.giao_dien.do_hoa import ThanhBuoc
from dangkynghiphep.giao_dien.don_nghi import TONG_LOAI, ChiTietDon, cac_buoc_don, danh_sach_nhan_xet, dong_y, khong_duyet
from dangkynghiphep.giao_dien.man_hinh.co_so import ManHinh, chu_cai, don_sach, nhan
from dangkynghiphep.giao_dien.thanh_phan import Chip, The, TrangThaiTrong, nut
from dangkynghiphep.nghiep_vu import danh_muc
from dangkynghiphep.nghiep_vu.thoi_gian import khoang

DAM = QFont.Weight.DemiBold


class ManHinhXetDuyet(ManHinh):
    TIEU_DE = "Xét duyệt"
    MO_TA = "Xem nhận xét về số ngày phép, trùng lịch, quân số rồi bấm Đồng ý hoặc Không duyệt."

    def __init__(self, kho):
        super().__init__(kho)
        self.loc = ""
        self.hang_loc = QHBoxLayout()
        self.hang_loc.setSpacing(6)
        self.nhom = QButtonGroup(self)
        self.than.addLayout(self.hang_loc)
        self.luoi = QGridLayout()
        self.luoi.setSpacing(16)
        self.luoi.setColumnStretch(0, 1)
        self.luoi.setColumnStretch(1, 1)
        self.than.addLayout(self.luoi)
        self.than.addStretch(1)

    def lam_moi(self) -> None:
        ds = sorted(self.kho.cac_don(danh_muc.CHO_DUYET), key=lambda d: (d["tu_ngay"], d["id"]))
        don_sach(self.hang_loc)
        cap = self.kho.cai_dat.cap
        buoc = [b for b in danh_muc.CHO_DUYET if any(d["trang_thai"] == b for d in ds)]
        if self.loc not in buoc:
            self.loc = ""
        if len(buoc) > 1:
            for ma, ten in [("", "Tất cả"), *((b, danh_muc.ten_trang_thai(b, cap)) for b in buoc)]:
                b = nut(f"{ten}  {sum(not ma or d['trang_thai'] == ma for d in ds)}", "the_loc")
                b.setCheckable(True)
                b.setChecked(ma == self.loc)
                b.clicked.connect(lambda _=False, m=ma: self._loc(m))
                self.nhom.addButton(b)
                self.hang_loc.addWidget(b)
            self.hang_loc.addStretch(1)
        don_sach(self.luoi)
        ds = [d for d in ds if not self.loc or d["trang_thai"] == self.loc]
        for i, d in enumerate(ds):
            self.luoi.addWidget(self._the(d), i // 2, i % 2)
        if not ds:
            t = The()
            trong = TrangThaiTrong("clipboard-check", "Không có đơn nào chờ duyệt", "Khi có người đăng ký nghỉ, đơn sẽ hiện ở đây.",
                                   "Đăng ký nghỉ")
            trong.bam.connect(lambda: self.di_toi.emit("dang_ky", None))
            t.noi_dung.addWidget(trong)
            self.luoi.addWidget(t, 0, 0, 1, 2)

    def _loc(self, ma: str) -> None:
        self.loc = ma
        self.lam_moi()

    def _the(self, d: dict) -> The:
        t = The(le=18)
        h = QHBoxLayout()
        h.setSpacing(12)
        h.addWidget(chu_cai(d["ho_ten"], 46, TONG_LOAI[d["loai"]]))
        c = QVBoxLayout()
        c.setSpacing(1)
        c.addWidget(nhan(d["ho_ten"], 16, QFont.Weight.Bold))
        c.addWidget(nhan(f"{d['chuc_vu']}, {d['don_vi']}", 13, mau=M.CHU_PHU))
        h.addLayout(c, 1)
        h.addWidget(Chip(danh_muc.LOAI_NGHI[d["loai"]], TONG_LOAI[d["loai"]]), 0, Qt.AlignmentFlag.AlignTop)
        t.noi_dung.addLayout(h)
        t.noi_dung.addWidget(nhan(f"{khoang(d['tu_ngay'], d['den_ngay'])}, {d['so_ngay']} ngày"
                                  + (f" và {d['ngay_duong']} ngày đường" if d["ngay_duong"] else ""), 16, DAM))
        t.noi_dung.addWidget(nhan(f"{d['ly_do']}. Nghỉ tại {d['noi_nghi']}.", 13.5, mau=M.CHU_PHU, xuong_dong=True))
        b = ThanhBuoc()
        b.dat(cac_buoc_don(d, self.kho))
        t.noi_dung.addWidget(b)
        nx = QVBoxLayout()
        nx.setSpacing(8)
        danh_sach_nhan_xet(nx, self.kho.xem_truoc(d))
        t.noi_dung.addLayout(nx)
        t.noi_dung.addStretch(1)
        h = QHBoxLayout()
        h.setSpacing(8)
        tren = d["trang_thai"] == "cho_cap_tren"
        xem = nut("Chi tiết", "nhe")
        xem.clicked.connect(lambda: self._mo(d["id"]))
        khong = nut("Không duyệt", "", "x")
        khong.clicked.connect(lambda: self._xong(khong_duyet(self, self.kho, d)))
        co = nut("Cấp trên đồng ý" if tren else "Đồng ý", "chinh", "check")
        co.clicked.connect(lambda: self._xong(dong_y(self, self.kho, d)))
        h.addWidget(xem)
        h.addStretch(1)
        h.addWidget(khong)
        h.addWidget(co)
        t.noi_dung.addLayout(h)
        return t

    def _mo(self, don_id: int) -> None:
        hop = ChiTietDon(self, self.kho, don_id)
        hop.exec()
        self._xong(True)

    def _xong(self, doi: bool) -> None:
        if doi:
            self.lam_moi()
            self.da_doi.emit()
