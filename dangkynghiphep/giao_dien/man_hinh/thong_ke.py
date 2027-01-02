"""Màn Thống kê: một câu nhận định, bốn con số, hai hình, bảng từng đồng chí; xuất Word, Excel."""

from __future__ import annotations

from datetime import date

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QButtonGroup, QHBoxLayout

from dangkynghiphep.bao_cao import bang_bieu
from dangkynghiphep.giao_dien.chu_de import M
from dangkynghiphep.giao_dien.do_hoa import CHU_GIAI_LOAI, BieuDoThang, ChuGiai, ThanhDonVi
from dangkynghiphep.giao_dien.don_nghi import hoi_noi_luu, mo_file
from dangkynghiphep.giao_dien.hop_thoai import bao_loi
from dangkynghiphep.giao_dien.man_hinh.co_so import ManHinh, nhan, o_chon
from dangkynghiphep.giao_dien.thanh_phan import The, TheChiSo, nut, o_bang, tao_bang
from dangkynghiphep.nghiep_vu import danh_muc, thong_ke
from dangkynghiphep.nghiep_vu.thoi_gian import khoang, ngay, viet

DAM = QFont.Weight.DemiBold


class ManHinhThongKe(ManHinh):
    TIEU_DE = "Thống kê"
    MO_TA = "Ai đã nghỉ, ai chưa nghỉ phép, đơn vị nào còn nhiều ngày phép."

    def __init__(self, kho):
        super().__init__(kho)
        self.ky, self.loc = "12_thang", "tat_ca"
        for chu, duoi, ten in (("Xuất Excel", "xlsx", "file-spreadsheet"), ("Xuất Word", "docx", "file-down")):
            b = self.tieu_de.them_nut(nut(chu, "chinh" if duoi == "docx" else "", ten))
            b.clicked.connect(lambda _=False, d=duoi: self.xuat(d))
        h = QHBoxLayout()
        h.setSpacing(6)
        nhom = QButtonGroup(self)
        for ma, ten in thong_ke.KY.items():
            b = nut(ten, "the_loc")
            b.setCheckable(True)
            b.setChecked(ma == self.ky)
            b.clicked.connect(lambda _=False, m=ma: self._doi(ky=m))
            nhom.addButton(b)
            h.addWidget(b)
        h.addStretch(1)
        self.don_vi = o_chon([("Toàn đơn vị", None)])
        self.don_vi.setMinimumWidth(190)
        self.don_vi.currentIndexChanged.connect(lambda _i: self._ve())
        h.addWidget(self.don_vi)
        self.than.addLayout(h)
        self.cau = nhan("", 17, QFont.Weight.Bold, M.LAM_DAM, True)
        self.cau.setStyleSheet(f"color: {M.LAM_DAM}; background: {M.LAM_NHAT}; border-radius: 14px; padding: 14px 18px;")
        self.than.addWidget(self.cau)
        h = QHBoxLayout()
        h.setSpacing(16)
        self.so = {}
        for ma, ten, hinh, tong in (("phep", "Lượt nghỉ phép", "luggage", "lam"), ("tt", "Lượt tranh thủ", "house", "ngoc"),
                                    ("ngay", "Ngày phép đã dùng", "calendar-days", "lam"), ("muon", "Về muộn", "clock", "ho_phach")):
            self.so[ma] = TheChiSo(ten, hinh, tong)
            h.addWidget(self.so[ma], 1)
        self.than.addLayout(h)
        h = QHBoxLayout()
        h.setSpacing(16)
        t = The()
        d = QHBoxLayout()
        d.addWidget(nhan("Số lượt nghỉ từng tháng", 15, DAM), 1)
        d.addWidget(ChuGiai(CHU_GIAI_LOAI))
        t.noi_dung.addLayout(d)
        self.cot = BieuDoThang()
        t.noi_dung.addWidget(self.cot)
        h.addWidget(t, 3)
        t = The()
        self.ten_dv = nhan("", 15, DAM)
        t.noi_dung.addWidget(self.ten_dv)
        self.thanh = ThanhDonVi()
        t.noi_dung.addWidget(self.thanh)
        t.noi_dung.addStretch(1)
        h.addWidget(t, 2)
        self.than.addLayout(h)
        t = The()
        h = QHBoxLayout()
        h.setSpacing(6)
        h.addWidget(nhan("Từng đồng chí", 15, DAM))
        h.addStretch(1)
        nhom = QButtonGroup(self)
        self.nut_loc = {}
        for ma in ("tat_ca", "chua", "het"):
            b = self.nut_loc[ma] = nut("", "the_loc")
            b.setCheckable(True)
            b.setChecked(ma == self.loc)
            b.clicked.connect(lambda _=False, m=ma: self._doi(loc=m))
            nhom.addButton(b)
            h.addWidget(b)
        t.noi_dung.addLayout(h)
        self.bang = tao_bang(["Họ và tên", "Chức vụ", "Đơn vị", "Lượt phép", "Lượt tranh thủ", "Phép đã dùng", "Còn lại", "Gần nhất"], 0)
        for k, r in ((1, 204), (2, 160), (3, 96), (4, 122), (5, 120), (6, 80), (7, 100)):
            self.bang.setColumnWidth(k, r)
        self.bang.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        t.noi_dung.addWidget(self.bang)
        self.than.addWidget(t)
        self.than.addStretch(1)

    def _doi(self, **moi) -> None:
        for k, v in moi.items():
            setattr(self, k, v)
        self._ve()

    def lam_moi(self) -> None:
        chon = self.don_vi.currentData()
        self.don_vi.blockSignals(True)
        self.don_vi.clear()
        self.don_vi.addItem("Toàn đơn vị", None)
        for v in self.kho.cac_don_vi():
            self.don_vi.addItem(v["ten"], v["id"])
        self.don_vi.setCurrentIndex(max(0, self.don_vi.findData(chon)))
        self.don_vi.blockSignals(False)
        self._ve()

    def _so_lieu(self) -> dict:
        return self.kho.thong_ke(*thong_ke.khoang_ky(self.ky, date.today()), self.don_vi.currentData())

    def _ve(self) -> None:
        s = self._so_lieu()
        self.cau.setText(thong_ke.nhan_dinh(s))
        ky = khoang(s["tu"], s["den"])
        self.so["phep"].dat(s["lan_phep"], ky)
        self.so["tt"].dat(s["lan_tranh_thu"], ky)
        self.so["ngay"].dat(s["da_dung"], f"trên {s['tieu_chuan']}, tính cả đợt sắp nghỉ")
        self.so["muon"].dat(s["ve_muon"], "so với giờ ghi trên giấy nghỉ")
        self.cot.dat(s["thang"])
        self.ten_dv.setText(f"Ngày phép năm {s['nam']} đã dùng")
        self.thanh.dat(s["don_vi"])
        self.nut_loc["tat_ca"].setText(f"Tất cả  {len(s['nguoi'])}")
        self.nut_loc["chua"].setText(f"Chưa nghỉ phép năm {s['nam']}  {len(s['chua_phep'])}")
        het = [n for n in s["nguoi"] if n["con"] <= 0]
        self.nut_loc["het"].setText(f"Đã hết phép  {len(het)}")
        ds = {"tat_ca": s["nguoi"], "chua": s["chua_phep"], "het": het}[self.loc]
        self.bang.setRowCount(len(ds))
        for i, n in enumerate(ds):
            for k, o in enumerate((o_bang(n["ho_ten"], True), o_bang(n["chuc_vu"]), o_bang(n["don_vi"]), o_bang(n["lan_phep"]),
                                   o_bang(n["lan_tranh_thu"]), o_bang(f"{n['da_dung']} / {n['tieu_chuan']}"), o_bang(n["con"]),
                                   o_bang(viet(n["gan_nhat"]) if n["gan_nhat"] else "Chưa nghỉ", mau=None if n["gan_nhat"] else M.CHU_MO))):
                self.bang.setItem(i, k, o)
        self.bang.setFixedHeight(44 + 46 * max(1, len(ds)))

    def xuat(self, duoi: str) -> None:
        s = self._so_lieu()
        dv = self.don_vi.currentData()
        pham_vi = self.don_vi.currentText() if dv else self.kho.cai_dat.ten_don_vi
        dich = hoi_noi_luu(self, "Lưu báo cáo", f"Bao-cao-nghi-{s['tu']}-den-{s['den']}.{duoi}",
                           "Word (*.docx)" if duoi == "docx" else "Excel (*.xlsx)")
        if not dich:
            return
        try:
            if duoi == "docx":
                bang_bieu.xuat_word(dich, s, pham_vi, self.kho.cai_dat)
            else:
                don = [d for d in self.kho.cac_don(danh_muc.DUOC_NGHI, don_vi_id=dv) if s["tu"] <= ngay(d["tu_ngay"]) <= s["den"]]
                bang_bieu.xuat_excel(dich, s, don, self.kho.cai_dat)
            mo_file(dich)
        except (ValueError, OSError) as loi:
            bao_loi(self, "Chưa lưu được", str(loi))
