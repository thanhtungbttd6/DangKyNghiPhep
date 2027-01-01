"""Màn Cài đặt: tên đơn vị, cách duyệt, số ngày phép, các đơn vị trực thuộc, mã PIN, sao lưu."""

from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QCheckBox, QFileDialog, QHBoxLayout, QLineEdit, QSpinBox, QVBoxLayout

from dangkynghiphep.cau_hinh import thu_muc_con
from dangkynghiphep.du_lieu import sao_luu
from dangkynghiphep.giao_dien.chu_de import M, phong
from dangkynghiphep.giao_dien.hieu_ung import thong_bao
from dangkynghiphep.giao_dien.hop_thoai import HopThoai, bao_loi, hoi_xac_nhan
from dangkynghiphep.giao_dien.man_hinh.co_so import (
    ManHinh, chip_hinh, don_sach, hang, nhan, o_chon, o_chu, quen_pin, qua_pin, truong,
)
from dangkynghiphep.giao_dien.thanh_phan import NutBieuTuong, The, nut
from dangkynghiphep.nghiep_vu.thoi_gian import viet_luc

DAM = QFont.Weight.DemiBold


def o_so(tu: int, den: int, duoi: str) -> QSpinBox:
    o = QSpinBox()
    o.setRange(tu, den)
    o.setSuffix(duoi)
    o.setFont(phong(14))
    return o


class ManHinhCaiDat(ManHinh):
    TIEU_DE = "Cài đặt"
    MO_TA = "Đặt một lần khi bắt đầu dùng. Nhớ bấm Lưu sau khi sửa."
    da_khoi_phuc = Signal()
    tao_lai_mau = Signal()

    def __init__(self, kho):
        super().__init__(kho)
        self.nut_luu = self.tieu_de.them_nut(nut("Lưu thay đổi", "chinh", "check"))
        self.nut_luu.clicked.connect(self.luu)
        hai = QHBoxLayout()
        hai.setSpacing(16)
        trai, phai = QVBoxLayout(), QVBoxLayout()
        for c in (trai, phai):
            c.setSpacing(16)
            hai.addLayout(c, 1)
        self.than.addLayout(hai)
        self.than.addStretch(1)

        self.o = {
            "ten_don_vi": o_chu("Tiểu đoàn 1"), "cap_tren": o_chu("Trung đoàn…"), "dia_danh": o_chu("Ghi ở dòng ngày tháng"),
            "cap": o_chon([("Tiểu đoàn", "tieu_doan"), ("Đại đội", "dai_doi")]),
            "cap_tren_duyet": o_chon([("Chỉ nghỉ phép", "phep"), ("Mọi loại nghỉ", "tat_ca"), ("Không, đơn vị tự duyệt", "khong")]),
            "chuc_vu_ky": o_chu("Tiểu đoàn trưởng"), "nguoi_ky": o_chu("Họ tên người ký"),
            "ngay_duoi_15": o_so(0, 60, " ngày"), "ngay_tu_15": o_so(0, 60, " ngày"), "ngay_tu_25": o_so(0, 60, " ngày"),
            "dac_biet_toi_da": o_so(1, 30, " ngày"), "tranh_thu_toi_da": o_so(1, 10, " ngày"),
            "tranh_thu_moi_thang": o_so(1, 8, " lần"), "vang_toi_da": o_so(5, 100, " %"),
        }
        o = self.o
        t = The("Đơn vị của tôi")
        t.noi_dung.addLayout(hang(truong("Tên đơn vị", o["ten_don_vi"]), truong("Cấp đang dùng", o["cap"])))
        t.noi_dung.addLayout(hang(truong("Đơn vị cấp trên", o["cap_tren"]), truong("Địa danh", o["dia_danh"])))
        t.noi_dung.addLayout(hang(truong("Chức vụ người ký", o["chuc_vu_ky"]), truong("Người ký", o["nguoi_ky"])))
        trai.addWidget(t)
        t = The("Cách duyệt đơn")
        t.noi_dung.addWidget(truong("Loại nghỉ nào phải chờ cấp trên phê duyệt?", o["cap_tren_duyet"],
                                    "Theo Thông tư 56/2025/TT-BQP, cấp trung đoàn trở lên giải quyết nghỉ phép."))
        t.noi_dung.addLayout(hang(truong("Nhắc khi vắng quá", o["vang_toi_da"], "Tính trên quân số từng đơn vị"),
                                  truong("Mỗi lần tranh thủ", o["tranh_thu_toi_da"], "Dài hơn thì nhắc"),
                                  truong("Một tháng", o["tranh_thu_moi_thang"], "Tranh thủ nhiều hơn thì nhắc")))
        trai.addWidget(t)
        t = The("Số ngày phép một năm")
        t.noi_dung.addLayout(hang(truong("Dưới 15 năm", o["ngay_duoi_15"]), truong("Từ 15 năm", o["ngay_tu_15"]),
                                  truong("Từ 25 năm", o["ngay_tu_25"]), truong("Phép đặc biệt", o["dac_biet_toi_da"])))
        self.bo_cuoi_tuan = QCheckBox("Không tính Thứ Bảy, Chủ nhật vào ngày phép")
        self.bo_cuoi_tuan.setFont(phong(14))
        t.noi_dung.addWidget(self.bo_cuoi_tuan)
        t.noi_dung.addWidget(nhan("Số ngày mặc định theo Điều 6, 7 Thông tư 56/2025/TT-BQP. Cách tính ngày cuối tuần làm theo hướng dẫn của đơn vị.",
                                  12.5, mau=M.CHU_PHU, xuong_dong=True))
        trai.addWidget(t)
        trai.addStretch(1)

        t = The()
        h = QHBoxLayout()
        h.addWidget(nhan("Các đơn vị trực thuộc", 15, DAM), 1)
        b = nut("Thêm đơn vị", "phu", "plus")
        b.clicked.connect(lambda: self._sua_don_vi(None))
        h.addWidget(b)
        t.noi_dung.addLayout(h)
        self.ds_dv = QVBoxLayout()
        self.ds_dv.setSpacing(6)
        t.noi_dung.addLayout(self.ds_dv)
        phai.addWidget(t)
        t = The("Mã PIN của chỉ huy")
        self.chu_pin = nhan("", 13.5, mau=M.CHU_PHU, xuong_dong=True)
        t.noi_dung.addWidget(self.chu_pin)
        h = QHBoxLayout()
        self.o_pin = o_chu("4 đến 8 chữ số")
        self.o_pin.setEchoMode(QLineEdit.EchoMode.Password)
        self.o_pin.setAccessibleName("Mã PIN mới")
        h.addWidget(self.o_pin, 1)
        b = nut("Đặt mã", "", "lock")
        b.clicked.connect(lambda: self._dat_pin(self.o_pin.text()))
        h.addWidget(b)
        self.nut_bo_pin = nut("Bỏ mã", "nhe", "lock-open")
        self.nut_bo_pin.clicked.connect(lambda: self._dat_pin(""))
        h.addWidget(self.nut_bo_pin)
        t.noi_dung.addLayout(h)
        phai.addWidget(t)
        t = The("Giữ an toàn dữ liệu")
        self.chu_luu = nhan("", 13.5, mau=M.CHU_PHU, xuong_dong=True)
        t.noi_dung.addWidget(self.chu_luu)
        h = QHBoxLayout()
        for chu, ten, viec in (("Sao lưu ra file", "upload", self._sao_luu), ("Khôi phục", "rotate-ccw", self._khoi_phuc)):
            b = nut(chu, "", ten)
            b.clicked.connect(viec)
            h.addWidget(b)
        h.addStretch(1)
        t.noi_dung.addLayout(h)
        if kho.la_mau:
            b = nut("Tạo lại dữ liệu mẫu", "nhe", "sparkles")
            b.clicked.connect(self._lai_mau)
            t.noi_dung.addWidget(b, 0, Qt.AlignmentFlag.AlignLeft)
        phai.addWidget(t)
        phai.addStretch(1)

    def lam_moi(self) -> None:
        cd = self.kho.cai_dat
        for k, o in self.o.items():
            v = getattr(cd, k)
            if isinstance(o, QSpinBox):
                o.setValue(v)
            elif isinstance(o, QLineEdit):
                o.setText(v)
            else:
                o.setCurrentIndex(max(0, o.findData(v)))
        self.bo_cuoi_tuan.setChecked(bool(cd.bo_cuoi_tuan))
        self._ve_phu()

    def _ve_phu(self) -> None:
        don_sach(self.ds_dv)
        ds = self.kho.cac_don_vi()
        for v in ds:
            h = QHBoxLayout()
            h.setSpacing(10)
            h.addWidget(chip_hinh("building-2", "lam" if v["la_dai_doi"] else "ngoc", 36))
            c = QVBoxLayout()
            c.setSpacing(0)
            c.addWidget(nhan(v["ten"], 14, DAM))
            c.addWidget(nhan(f"{v['quan_so']} đồng chí. " + ("Đơn qua đại đội trước" if v["la_dai_doi"] else "Đơn gửi thẳng chỉ huy đơn vị"),
                             12.5, mau=M.CHU_PHU))
            h.addLayout(c, 1)
            a = NutBieuTuong("pencil", "Sửa")
            a.clicked.connect(lambda _=False, x=v: self._sua_don_vi(x))
            b = NutBieuTuong("trash-2", "Xoá", True)
            b.clicked.connect(lambda _=False, x=v: self._xoa_don_vi(x))
            h.addWidget(a)
            h.addWidget(b)
            self.ds_dv.addLayout(h)
        if not ds:
            self.ds_dv.addWidget(nhan("Chưa có đơn vị nào. Bấm Thêm đơn vị, ví dụ: Tiểu đoàn bộ, Đại đội 1.", 13.5, mau=M.CHU_PHU, xuong_dong=True))
        co = self.kho.co_pin()
        self.chu_pin.setText("Đang bật. Duyệt đơn và đổi cài đặt phải nhập mã PIN." if co else
                             "Chưa đặt. Ai dùng máy này cũng duyệt được đơn. Nên đặt mã nếu nhiều người dùng chung máy.")
        self.nut_bo_pin.setVisible(co)
        self.o_pin.clear()
        luc = self.kho.lay_thong_tin("sao_luu_luc")
        self.chu_luu.setText((f"Sao lưu gần nhất lúc {viet_luc(luc)}." if luc else "Chưa sao lưu lần nào.")
                             + " Nên sao lưu mỗi tuần và cất file ở USB của đơn vị.")

    def luu(self) -> None:
        if not qua_pin(self, self.kho):
            return
        gt = {}
        for k, o in self.o.items():
            gt[k] = o.value() if isinstance(o, QSpinBox) else o.text().strip() if isinstance(o, QLineEdit) else o.currentData()
        if not gt["ten_don_vi"]:
            bao_loi(self, "Chưa lưu được", "Hãy ghi tên đơn vị.")
            return
        self.kho.dat_thong_tin(**gt, bo_cuoi_tuan=int(self.bo_cuoi_tuan.isChecked()))
        self.da_doi.emit()
        thong_bao(self, "thanh_cong", "Đã lưu cài đặt")

    def _sua_don_vi(self, v: dict | None) -> None:
        if not qua_pin(self, self.kho):
            return
        hop = HopThoai(self, "Sửa đơn vị" if v else "Thêm đơn vị", "building-2", rong=440)
        ten, kh = o_chu("Đại đội 1", v["ten"] if v else ""), o_chu("c1", v["ky_hieu"] if v else "")
        la = QCheckBox("Đơn nghỉ phải qua chỉ huy đại đội trước")
        la.setFont(phong(14))
        la.setChecked(bool(v["la_dai_doi"]) if v else True)
        hop.than.addLayout(hang(truong("Tên đơn vị", ten), truong("Viết tắt", kh)))
        hop.than.addWidget(la)
        loi = nhan("", 13, mau=M.DO)
        hop.than.addWidget(loi)
        hop.them_nut(nut("Thôi", "nhe")).clicked.connect(hop.reject)
        b = hop.them_nut(nut("Lưu", "chinh", "check"))
        b.setDefault(True)

        def luu():
            try:
                self.kho.luu_don_vi(ten.text(), kh.text(), la.isChecked(), v and v["id"])
                hop.accept()
            except ValueError as e:
                loi.setText(str(e))
        b.clicked.connect(luu)
        ten.setFocus()
        if hop.exec():
            self._ve_phu()
            self.da_doi.emit()

    def _xoa_don_vi(self, v: dict) -> None:
        if not qua_pin(self, self.kho) or not hoi_xac_nhan(self, f"Xoá {v['ten']}?", "Chỉ xoá được đơn vị không còn quân nhân.", "Xoá", True):
            return
        try:
            self.kho.xoa_don_vi(v["id"])
        except ValueError as loi:
            bao_loi(self, "Chưa xoá được", str(loi))
        self._ve_phu()
        self.da_doi.emit()

    def _dat_pin(self, pin: str) -> None:
        if not pin and not self.kho.co_pin():
            self.o_pin.setFocus()
            return
        if not qua_pin(self, self.kho):
            return
        try:
            self.kho.dat_pin(pin)
        except ValueError as loi:
            bao_loi(self, "Chưa đặt được mã", str(loi))
            return
        quen_pin()
        self._ve_phu()
        thong_bao(self, "thanh_cong", "Đã đặt mã PIN" if pin else "Đã bỏ mã PIN", "Hãy ghi lại và cất nơi an toàn." if pin else "")

    def _sao_luu(self) -> None:
        ten, _ = QFileDialog.getSaveFileName(self, "Sao lưu", str(thu_muc_con("sao-luu") / sao_luu.ten_goi_y()), "Bản sao lưu (*.db)")
        if ten:
            try:
                sao_luu.sao_luu(self.kho, ten)
                thong_bao(self, "thanh_cong", "Đã sao lưu", ten)
            except (ValueError, OSError) as loi:
                bao_loi(self, "Chưa sao lưu được", str(loi))
            self._ve_phu()

    def _khoi_phuc(self) -> None:
        if not qua_pin(self, self.kho):
            return
        ten, _ = QFileDialog.getOpenFileName(self, "Chọn bản sao lưu", str(thu_muc_con("sao-luu")), "Bản sao lưu (*.db)")
        if not ten or not hoi_xac_nhan(self, "Thay dữ liệu đang dùng?", f"Dữ liệu hiện tại được thay bằng bản sao lưu đã chọn. Bản hiện tại "
                                       f"được cất lại lúc {datetime.now():%H:%M} trong thư mục sao-luu.", "Khôi phục", True):
            return
        try:
            cu = sao_luu.khoi_phuc(self.kho, ten)
        except (ValueError, OSError) as loi:
            bao_loi(self, "Chưa khôi phục được", str(loi))
            return
        quen_pin()
        self.lam_moi()
        self.da_khoi_phuc.emit()
        thong_bao(self, "thanh_cong", "Đã khôi phục", f"Dữ liệu cũ cất ở {cu.name}.")

    def _lai_mau(self) -> None:
        if hoi_xac_nhan(self, "Tạo lại dữ liệu mẫu?", "Những gì đã thử trong dữ liệu mẫu sẽ mất. Dữ liệu thật không bị ảnh hưởng.", "Tạo lại"):
            self.tao_lai_mau.emit()
