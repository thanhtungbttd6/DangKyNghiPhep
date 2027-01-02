"""Màn Sổ theo dõi: mọi đợt nghỉ, xem dạng danh sách hoặc dạng lịch tháng."""

from __future__ import annotations

from datetime import date, datetime, timedelta

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QButtonGroup, QHBoxLayout, QVBoxLayout, QWidget

from dangkynghiphep.giao_dien import bieu_tuong
from dangkynghiphep.giao_dien.chu_de import M
from dangkynghiphep.giao_dien.do_hoa import CHU_GIAI_LOAI, ChuGiai, LichNghi
from dangkynghiphep.giao_dien.don_nghi import ChiTietDon, DongDon, ghi_ve
from dangkynghiphep.giao_dien.man_hinh.co_so import ManHinh, don_sach, nhan, o_chon, o_chu
from dangkynghiphep.giao_dien.thanh_phan import NutBieuTuong, The, TrangThaiTrong, nut
from dangkynghiphep.nghiep_vu import danh_muc, phep
from dangkynghiphep.nghiep_vu.thoi_gian import khoang

DAM = QFont.Weight.DemiBold
LOC = [("dang", "Đang nghỉ", ("dang_nghi",)), ("sap", "Sắp đi", ("da_duyet",)), ("cho", "Chưa duyệt", danh_muc.CHO_DUYET),
       ("xong", "Đã về", ("da_ve",)), ("bo", "Đã huỷ", ("khong_duyet", "da_huy")), ("het", "Tất cả", None)]
MOT_LAN = 40


class ManHinhSoTheoDoi(ManHinh):
    TIEU_DE = "Sổ theo dõi"
    MO_TA = "Ai đang nghỉ, ai sắp đi, ai đã về. Bấm vào một dòng để xem, sửa, gia hạn hoặc in giấy."

    def __init__(self, kho):
        super().__init__(kho)
        self.loc, self.kieu, self.so_hien = "dang", "danh_sach", MOT_LAN
        self.thang = date.today().replace(day=1)
        nhom = QButtonGroup(self)
        self.nut_kieu = {}
        for ma, ten, hinh in (("danh_sach", "Danh sách", "notebook-tabs"), ("lich", "Lịch tháng", "calendar-range")):
            b = nut(ten, "the_loc", hinh)
            b.setCheckable(True)
            b.setChecked(ma == self.kieu)
            b.toggled.connect(lambda bat, nut_=b, h=hinh: nut_.setIcon(bieu_tuong.icon(h, M.THE if bat else M.CHU_PHU, 16)))
            b.setIcon(bieu_tuong.icon(hinh, M.THE if ma == self.kieu else M.CHU_PHU, 16))
            b.clicked.connect(lambda _=False, m=ma: self._doi_kieu(m))
            nhom.addButton(b)
            self.nut_kieu[ma] = b
            self.tieu_de.them_nut(b)

        t = The(le=16)
        h = QHBoxLayout()
        h.setSpacing(10)
        self.tim = o_chu("Tìm theo tên, số giấy, nơi nghỉ")
        self.tim.addAction(bieu_tuong.icon("search", M.CHU_MO, 18), self.tim.ActionPosition.LeadingPosition)
        self.tim.textChanged.connect(self._loc_lai)
        h.addWidget(self.tim, 1)
        self.don_vi = o_chon([("Mọi đơn vị", None)])
        self.don_vi.setMinimumWidth(190)
        self.don_vi.currentIndexChanged.connect(self._loc_lai)
        h.addWidget(self.don_vi)
        t.noi_dung.addLayout(h)
        self.hang_loc = QWidget()
        self.loc_bc = QHBoxLayout(self.hang_loc)
        self.loc_bc.setContentsMargins(0, 0, 0, 0)
        self.loc_bc.setSpacing(6)
        t.noi_dung.addWidget(self.hang_loc)

        self.hang_thang = QWidget()
        h = QHBoxLayout(self.hang_thang)
        h.setContentsMargins(0, 0, 0, 0)
        for ten, goi_y, lech in (("chevron-left", "Tháng trước", -1), ("chevron-right", "Tháng sau", 1)):
            b = NutBieuTuong(ten, goi_y, co=36)
            b.clicked.connect(lambda _=False, k=lech: self._doi_thang(k))
            h.addWidget(b)
            if lech == -1:
                self.ten_thang = nhan("", 16, QFont.Weight.Bold)
                self.ten_thang.setMinimumWidth(130)
                self.ten_thang.setAlignment(Qt.AlignmentFlag.AlignCenter)
                h.addWidget(self.ten_thang)
        h.addStretch(1)
        h.addWidget(ChuGiai(CHU_GIAI_LOAI))
        t.noi_dung.addWidget(self.hang_thang)
        self.cot = QVBoxLayout()
        self.cot.setSpacing(2)
        t.noi_dung.addLayout(self.cot)
        self.lich = LichNghi("Tháng này chưa có đồng chí nào nghỉ.")
        self.lich.bam.connect(self.mo_don)
        t.noi_dung.addWidget(self.lich)
        self.than.addWidget(t)
        self.than.addStretch(1)

    def _doi_kieu(self, ma: str) -> None:
        self.kieu = ma
        self.nut_kieu[ma].setChecked(True)
        self._ve()

    def _doi_thang(self, k: int) -> None:
        self.thang = (self.thang + timedelta(32)).replace(day=1) if k > 0 else (self.thang - timedelta(1)).replace(day=1)
        self._ve()

    def _doi_loc(self, ma: str) -> None:
        self.loc = ma
        self._loc_lai()

    def _loc_lai(self, *_a) -> None:
        self.so_hien = MOT_LAN
        self._ve()

    def lam_moi(self) -> None:
        chon = self.don_vi.currentData()
        self.don_vi.blockSignals(True)
        self.don_vi.clear()
        self.don_vi.addItem("Mọi đơn vị", None)
        for v in self.kho.cac_don_vi():
            self.don_vi.addItem(v["ten"], v["id"])
        self.don_vi.setCurrentIndex(max(0, self.don_vi.findData(chon)))
        self.don_vi.blockSignals(False)
        self._ve()

    def _ve(self) -> None:
        la_lich = self.kieu == "lich"
        for w in (self.lich, self.hang_thang):
            w.setVisible(la_lich)
        self.hang_loc.setVisible(not la_lich)
        don_sach(self.cot)
        loc = {"don_vi_id": self.don_vi.currentData(), "tim": self.tim.text()}
        if la_lich:
            cuoi = (self.thang + timedelta(32)).replace(day=1) - timedelta(1)
            self.ten_thang.setText(f"Tháng {self.thang.month}/{self.thang.year}")
            self.lich.dat(self.kho.cac_don(danh_muc.CON_HIEU_LUC, tu=self.thang, den=cuoi, **loc), self.thang, cuoi.day, date.today())
            return
        ds = self.kho.cac_don(**loc)
        don_sach(self.loc_bc)
        for ma, ten, tt in LOC:
            so = sum(tt is None or d["trang_thai"] in tt for d in ds)
            if ma == "cho" and not so and self.loc != "cho":    # chỉ còn với đơn cũ
                continue
            b = nut(f"{ten}  {so}", "the_loc")
            b.setCheckable(True)
            b.setChecked(ma == self.loc)
            b.clicked.connect(lambda _=False, m=ma: self._doi_loc(m))
            self.loc_bc.addWidget(b)
        self.loc_bc.addStretch(1)
        chon = next(tt for ma, _, tt in LOC if ma == self.loc)
        ds = [d for d in ds if chon is None or d["trang_thai"] in chon]
        bay_gio = datetime.now()
        if self.loc in ("dang", "sap"):
            ds.sort(key=lambda d: (not phep.qua_han(d, bay_gio), d["den_ngay"] if self.loc == "dang" else d["tu_ngay"]))
        for d in ds[:self.so_hien]:
            b = None
            if d["trang_thai"] == "dang_nghi":
                b = nut("Ghi đã về", "", "log-in")
                b.clicked.connect(lambda _=False, x=d: self._xong(ghi_ve(self, self.kho, x)))
            w = DongDon(d, f"{d['ma']}. {d['don_vi']}. {danh_muc.LOAI_NGHI[d['loai']]} {khoang(d['tu_ngay'], d['den_ngay'])}"
                           + (f", {d['noi_nghi']}" if d["noi_nghi"] else ""), b)
            w.bam.connect(self.mo_don)
            self.cot.addWidget(w)
        if len(ds) > self.so_hien:
            b = nut(f"Xem thêm {len(ds) - self.so_hien} đợt", "nhe", "chevron-down")
            b.clicked.connect(self._them)
            self.cot.addWidget(b, 0, Qt.AlignmentFlag.AlignHCenter)
        if not ds:
            self.cot.addWidget(TrangThaiTrong("notebook-tabs", "Không có ai ở mục này", "Thử chọn mục khác hoặc xoá chữ trong ô tìm."))

    def _them(self) -> None:
        self.so_hien += MOT_LAN
        self._ve()

    def _xong(self, doi: bool) -> None:
        if doi:
            self._ve()
            self.da_doi.emit()

    def mo_don(self, don_id: int) -> None:
        hop = ChiTietDon(self, self.kho, don_id)
        hop.da_doi.connect(self.da_doi)
        hop.sua.connect(lambda i: self.di_toi.emit("sua", i))
        hop.exec()
        self._ve()
