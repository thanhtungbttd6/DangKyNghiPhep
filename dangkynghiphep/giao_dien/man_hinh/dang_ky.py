"""Màn Nhập đợt nghỉ: chọn người, loại nghỉ, ngày rồi ghi vào sổ. Cột phải cho biết ngay có ổn không. Cũng dùng để sửa, gia hạn."""

from __future__ import annotations

from datetime import date, timedelta

from PySide6.QtCore import QRectF, QSize, Qt, QTime, Signal
from PySide6.QtGui import QFont, QPainter, QPen
from PySide6.QtWidgets import QAbstractButton, QButtonGroup, QHBoxLayout, QSpinBox, QTimeEdit, QVBoxLayout, QWidget

from dangkynghiphep.giao_dien import bieu_tuong
from dangkynghiphep.giao_dien.chu_de import MAU_LOAI, M, phong
from dangkynghiphep.giao_dien.do_hoa import LichThangNho, ThanhPhep
from dangkynghiphep.giao_dien.don_nghi import ChiTietDon, DongDon, danh_sach_nhan_xet
from dangkynghiphep.giao_dien.hieu_ung import thong_bao
from dangkynghiphep.giao_dien.hop_thoai import bao_loi
from dangkynghiphep.giao_dien.man_hinh.co_so import (
    ManHinh, chu_cai, dat_ngay, doc_ngay, don_sach, hang, nhan, o_chon, o_chu, o_ngay, truong,
)
from dangkynghiphep.giao_dien.thanh_phan import The, nut
from dangkynghiphep.nghiep_vu import danh_muc
from dangkynghiphep.nghiep_vu.kiem_tra import CHAN
from dangkynghiphep.nghiep_vu.phep import so_ngay_nghi, vang_ngay
from dangkynghiphep.nghiep_vu.thoi_gian import cac_ngay, khoang, ngay

DAM = QFont.Weight.DemiBold
HINH_LOAI = {"phep": "luggage", "tranh_thu": "house", "dac_biet": "heart-handshake"}


class NutLoai(QAbstractButton):
    """Ô lớn chọn loại nghỉ: hình, tên, một dòng giải thích."""

    def __init__(self, ma: str):
        super().__init__()
        self.ma = ma
        self.setText(danh_muc.LOAI_NGHI[ma])
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(146)

    def sizeHint(self) -> QSize:  # noqa: N802
        return QSize(148, 146)

    def paintEvent(self, _e):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        mau, chon = MAU_LOAI[self.ma], self.isChecked()
        o = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        p.setPen(QPen(M.q(mau if chon or self.hasFocus() else M.VIEN_DAM), 2 if chon else 1))
        p.setBrush(M.q(mau, 22) if chon else M.q(M.THE))
        p.drawRoundedRect(o, 14, 14)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(M.q(mau, 255 if chon else 30))
        p.drawRoundedRect(QRectF(16, 16, 40, 40), 12, 12)
        p.drawPixmap(26, 26, bieu_tuong.anh(HINH_LOAI[self.ma], M.THE if chon else mau, 20, net=2))
        if chon:
            p.setBrush(M.q(mau))
            p.drawEllipse(QRectF(self.width() - 36, 16, 20, 20))
            p.drawPixmap(self.width() - 32, 20, bieu_tuong.anh("check", M.THE, 12, net=3))
        p.setPen(M.q(M.CHU))
        p.setFont(phong(15, QFont.Weight.Bold))
        p.drawText(QRectF(16, 64, self.width() - 32, 22), Qt.AlignmentFlag.AlignVCenter, self.text())
        p.setPen(M.q(M.CHU_PHU))
        p.setFont(phong(12))
        p.drawText(QRectF(16, 86, self.width() - 26, 54), int(Qt.TextFlag.TextWordWrap), danh_muc.MO_TA_LOAI[self.ma])
        p.end()


class DongNguoi(QWidget):
    bam = Signal(int)

    def __init__(self, q: dict):
        super().__init__()
        self.q = q
        self.setObjectName("dongNguoi")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        self.setStyleSheet(f"QWidget#dongNguoi {{ border-radius: 10px; }} QWidget#dongNguoi:hover {{ background: {M.LAM_NHAT_2}; }}")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        h = QHBoxLayout(self)
        h.setContentsMargins(8, 6, 8, 6)
        h.setSpacing(12)
        h.addWidget(chu_cai(q["ho_ten"], 36))
        h.addWidget(nhan(q["ho_ten"], 14, DAM))
        h.addWidget(nhan(f"{q['chuc_vu']}, {q['don_vi']}", 13, mau=M.CHU_PHU), 1)
        h.addWidget(nhan(q["ma"], 12.5, mau=M.CHU_MO))

    def mouseReleaseEvent(self, _e):  # noqa: N802
        self.bam.emit(self.q["id"])


class ManHinhDangKy(ManHinh):
    TIEU_DE = "Nhập đợt nghỉ"
    MO_TA = "Chọn người, chọn loại nghỉ, chọn ngày rồi bấm Ghi vào sổ."

    def __init__(self, kho):
        super().__init__(kho, rong_ben=368)
        self.qn: dict | None = None
        self.dang_sua: int | None = None
        self.vua_nhap: list[int] = []
        self._tu_dat = False

        # 1. Ai nghỉ
        t = The("1. Ai nghỉ?")
        self.tim = o_chu("Gõ tên rồi nhấn Enter")
        self.tim.setMinimumHeight(28)
        self.tim.addAction(bieu_tuong.icon("search", M.CHU_MO, 18), self.tim.ActionPosition.LeadingPosition)
        self.tim.textChanged.connect(self._tim)
        self.tim.returnPressed.connect(self._enter)
        t.noi_dung.addWidget(self.tim)
        self.ket_qua = QVBoxLayout()
        self.ket_qua.setSpacing(2)
        t.noi_dung.addLayout(self.ket_qua)
        self.than.addWidget(t)

        # 2. Loại nghỉ
        t = The("2. Nghỉ loại nào?")
        h = QHBoxLayout()
        h.setSpacing(12)
        self.loai = QButtonGroup(self)
        self.nut_loai = {}
        for ma in danh_muc.LOAI_NGHI:
            b = self.nut_loai[ma] = NutLoai(ma)
            self.loai.addButton(b)
            h.addWidget(b, 1)
        self.nut_loai["phep"].setChecked(True)
        self.loai.buttonClicked.connect(self._doi_loai)
        t.noi_dung.addLayout(h)
        self.than.addWidget(t)

        # 3. Thời gian, nơi nghỉ
        t = The("3. Nghỉ từ ngày nào, ở đâu?")
        self.nhanh = QHBoxLayout()
        self.nhanh.setSpacing(6)
        t.noi_dung.addLayout(self.nhanh)
        mai = date.today() + timedelta(1)
        self.tu, self.den = o_ngay(mai), o_ngay(mai + timedelta(6))
        self.gio_di, self.gio_ve = self._o_gio("07:00"), self._o_gio("17:00")
        t.noi_dung.addLayout(hang(truong("Ngày đi", self.tu), truong("Giờ đi", self.gio_di), truong("Ngày về", self.den),
                                  truong("Giờ về", self.gio_ve)))
        self.tu.setMinimumWidth(138)
        self.den.setMinimumWidth(138)
        self.noi = o_chu("Ví dụ: Xã Vũ Thư, Thái Bình")
        self.ly_do = o_chon([], sua_duoc=True)
        self.ly_do.lineEdit().setPlaceholderText("Chọn hoặc gõ lý do")
        t.noi_dung.addLayout(hang(truong("Nơi nghỉ", self.noi), truong("Lý do", self.ly_do)))
        self.phuong_tien = o_chon(danh_muc.PHUONG_TIEN, sua_duoc=True)
        self.sdt = o_chu("Số gọi được khi nghỉ")
        self.duong = QSpinBox()
        self.duong.setRange(0, 10)
        self.duong.setSuffix(" ngày")
        self.duong.setFont(phong(14))
        self.truong_duong = truong("Ngày đi đường", self.duong, "Không trừ vào phép")
        t.noi_dung.addLayout(hang(truong("Đi bằng", self.phuong_tien), truong("Điện thoại liên hệ", self.sdt), self.truong_duong))
        self.than.addWidget(t)
        self.than.addStretch(1)

        # Cột phải: xem trước
        t = The()
        self.lich = LichThangNho()
        t.noi_dung.addWidget(self.lich)
        self.so_ngay = nhan("", 24, QFont.Weight.ExtraBold)
        t.noi_dung.addWidget(self.so_ngay)
        self.chu_phep = nhan("", 13, mau=M.CHU_PHU, xuong_dong=True)
        self.thanh_phep = ThanhPhep()
        t.noi_dung.addWidget(self.thanh_phep)
        t.noi_dung.addWidget(self.chu_phep)
        self.ben.addWidget(t)
        t = The("Xem trước khi ghi")
        self.nhan_xet = QVBoxLayout()
        self.nhan_xet.setSpacing(10)
        t.noi_dung.addLayout(self.nhan_xet)
        self.nut_gui = nut("Ghi vào sổ", "chinh", "check")
        self.nut_gui.setMinimumHeight(46)
        self.nut_gui.clicked.connect(self.gui)
        t.noi_dung.addWidget(self.nut_gui)
        self.nut_thoi = nut("Thôi, không sửa", "nhe")
        self.nut_thoi.clicked.connect(self.bo_sua)
        self.nut_thoi.hide()
        t.noi_dung.addWidget(self.nut_thoi)
        self.ben.addWidget(t)
        self.the_vua = The("Vừa nhập")
        self.ds_vua = QVBoxLayout()
        self.ds_vua.setSpacing(0)
        self.the_vua.noi_dung.addLayout(self.ds_vua)
        self.the_vua.hide()
        self.ben.addWidget(self.the_vua)
        self.ben.addStretch(1)

        for o in (self.tu, self.den):
            o.dateChanged.connect(self._doi_ngay)
        self.duong.valueChanged.connect(self._xem)
        self._doi_loai()
        self._tim("")

    @staticmethod
    def _o_gio(gio: str) -> QTimeEdit:
        o = QTimeEdit(QTime.fromString(gio, "HH:mm"))
        o.setDisplayFormat("HH:mm")
        o.setFont(phong(14, DAM))
        return o

    def ma_loai(self) -> str:
        return self.loai.checkedButton().ma

    # ---------- chọn người ----------
    def _tim(self, chu: str) -> None:
        if self.qn:
            return
        don_sach(self.ket_qua)
        if not chu.strip():
            self.ket_qua.addWidget(nhan("Danh sách hiện ra khi gõ tên.", 13, mau=M.CHU_MO))
            return
        ds = self.kho.cac_quan_nhan(tim=chu)
        for q in ds[:5]:
            w = DongNguoi(q)
            w.bam.connect(self.chon)
            self.ket_qua.addWidget(w)
        if not ds:
            self.ket_qua.addWidget(nhan("Không tìm thấy ai. Hãy kiểm tra lại tên hoặc thêm ở màn Quân nhân.", 13, mau=M.HO_PHACH))
        elif len(ds) > 5:
            self.ket_qua.addWidget(nhan(f"Còn {len(ds) - 5} đồng chí nữa, hãy gõ thêm.", 13, mau=M.CHU_MO))

    def _enter(self) -> None:
        """Gõ tên rồi nhấn Enter: chọn người đầu tiên trong danh sách."""
        ds = self.kho.cac_quan_nhan(tim=self.tim.text()) if self.tim.text().strip() else []
        if ds:
            self.chon(ds[0]["id"])

    def chon(self, quan_nhan_id: int) -> None:
        self.qn = self.kho.quan_nhan(quan_nhan_id)
        q = self.qn
        self.tim.hide()
        don_sach(self.ket_qua)
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(14)
        h.addWidget(chu_cai(q["ho_ten"], 52))
        c = QVBoxLayout()
        c.setSpacing(1)
        c.addWidget(nhan(q["ho_ten"], 18, QFont.Weight.Bold))
        c.addWidget(nhan(", ".join(filter(None, (q["cap_bac"], q["chuc_vu"], q["don_vi"]))), 13.5, mau=M.CHU_PHU))
        h.addLayout(c, 1)
        b = nut("Đổi người", "nhe", "rotate-ccw")
        b.clicked.connect(self.bo_chon)
        b.setVisible(not self.dang_sua)
        h.addWidget(b)
        self.ket_qua.addWidget(w)
        self.noi.setText(q["que_quan"])
        self.sdt.setText(q["so_dien_thoai"])
        self._xem()

    def bo_chon(self) -> None:
        self.qn = None
        self.tim.show()
        self.tim.clear()
        self._tim("")
        self.tim.setFocus()
        self._xem()

    # ---------- loại, ngày ----------
    def _doi_loai(self, *_a) -> None:
        loai, hom_nay = self.ma_loai(), date.today()
        tt = loai == "tranh_thu"
        chu = self.ly_do.currentText()
        cu = {x for ds in danh_muc.LY_DO_GOI_Y.values() for x in ds}
        self.ly_do.clear()
        self.ly_do.addItems(danh_muc.LY_DO_GOI_Y[loai])
        if chu and chu not in cu:
            self.ly_do.setCurrentText(chu)
        elif loai == "dac_biet":
            self.ly_do.setCurrentIndex(-1)
        self.truong_duong.setVisible(not tt)
        self.gio_di.setTime(QTime(17, 0) if tt else QTime(7, 0))
        self.gio_ve.setTime(QTime(18, 0) if tt else QTime(17, 0))
        don_sach(self.nhanh)
        thu6 = hom_nay + timedelta((4 - hom_nay.weekday()) % 7)
        if tt:
            muc = [("Cuối tuần này", thu6, 3), ("Cuối tuần sau", thu6 + timedelta(7), 3), ("Một ngày", None, 1)]
        else:
            muc = [(f"{n} ngày", None, n) for n in ((3, 5, 10) if loai == "dac_biet" else (5, 7, 10, 15))]
        for chu, tu, n in muc:
            b = nut(chu, "the_loc")
            b.setStyleSheet(f"border: 1px solid {M.VIEN_DAM};")
            b.clicked.connect(lambda _=False, a=tu, k=n: self._dat_khoang(a or doc_ngay(self.tu), k))
            self.nhanh.addWidget(b)
        self.nhanh.addStretch(1)
        self._dat_khoang(thu6 if tt else max(doc_ngay(self.tu), hom_nay), 3 if tt else 3 if loai == "dac_biet" else 7)

    def _dat_khoang(self, tu: date, so: int) -> None:
        """Đặt ngày đi và ngày về sao cho được nghỉ đúng ``so`` ngày (cộng ngày đi đường)."""
        them = self.duong.value() if self.ma_loai() != "tranh_thu" else 0
        den = tu + timedelta(so + them - 1)
        while so_ngay_nghi(self.ma_loai(), tu, den, them, self.kho.cai_dat) < so:
            den += timedelta(1)
        self._tu_dat = True
        dat_ngay(self.tu, tu)
        dat_ngay(self.den, den)
        self._tu_dat = False
        self._xem()

    def _doi_ngay(self) -> None:
        if self._tu_dat:
            return
        if self.sender() is self.tu and doc_ngay(self.den) < doc_ngay(self.tu):
            dat_ngay(self.den, doc_ngay(self.tu))
        self._xem()

    def _du_lieu(self) -> dict:
        loai = self.ma_loai()
        return {"quan_nhan_id": self.qn["id"] if self.qn else 0, "loai": loai, "tu_ngay": doc_ngay(self.tu),
                "den_ngay": doc_ngay(self.den), "gio_di": self.gio_di.time().toString("HH:mm"),
                "gio_ve": self.gio_ve.time().toString("HH:mm"), "ngay_duong": 0 if loai == "tranh_thu" else self.duong.value(),
                "noi_nghi": self.noi.text(), "ly_do": self.ly_do.currentText(), "phuong_tien": self.phuong_tien.currentText(),
                "so_dien_thoai": self.sdt.text(), **({"id": self.dang_sua} if self.dang_sua else {})}

    def _xem(self, *_a) -> None:
        d = self._du_lieu()
        tu, den, loai = d["tu_ngay"], d["den_ngay"], d["loai"]
        vang = {}
        if den < tu:
            den = tu
        so = so_ngay_nghi(loai, tu, den, d["ngay_duong"], self.kho.cai_dat)
        if self.qn:
            cung = [x for x in self.kho.cac_don(danh_muc.DUOC_NGHI, tu=tu - timedelta(45), den=den + timedelta(45),
                                                don_vi_id=self.qn["don_vi_id"]) if x["quan_nhan_id"] != self.qn["id"]]
            quanh = cac_ngay(tu - timedelta(35), min(den, tu + timedelta(120)) + timedelta(45))
            vang = {n: k for n in quanh if (k := sum(vang_ngay(x, n) for x in cung))}
        self.lich.dat(tu, min(den, tu + timedelta(48)), loai, vang)
        self.so_ngay.setText(f"{so} ngày" + (f" + {d['ngay_duong']} ngày đường" if d["ngay_duong"] else ""))
        co = bool(self.qn) and loai == "phep"
        self.thanh_phep.setVisible(co)
        self.chu_phep.setVisible(bool(self.qn))
        if co:
            p = self.kho.phep_nam(self.qn, tu.year, self.dang_sua)
            self.thanh_phep.dat(p, so)
            self.chu_phep.setText(f"Phép năm {tu.year}: cả năm {p['tieu_chuan']} ngày, đã dùng {p['da_dung']}"
                                  + (f", chưa duyệt {p['dang_cho']}" if p["dang_cho"] else "") + ".")
        else:
            self.chu_phep.setText(f"Chấm vàng là ngày đã có người khác ở {self.qn['don_vi']} nghỉ." if self.qn else "")
        if self.qn:
            ds = self.kho.xem_truoc(d)
            danh_sach_nhan_xet(self.nhan_xet, ds)
            self.nut_gui.setEnabled(not any(n.muc == CHAN for n in ds))
        else:
            don_sach(self.nhan_xet)
            self.nhan_xet.addWidget(nhan("Hãy chọn người nghỉ. Phần mềm sẽ kiểm tra số ngày phép, trùng lịch và quân số.", 13.5,
                                         mau=M.CHU_PHU, xuong_dong=True))
            self.nut_gui.setEnabled(False)

    # ---------- ghi, sửa ----------
    def sua(self, don_id: int) -> None:
        """Mở một đợt đã nhập để sửa ngày, gia hạn…"""
        d = self.kho.don(don_id)
        self.bo_sua()
        self.dang_sua = don_id
        self.nut_loai[d["loai"]].setChecked(True)
        self._doi_loai()
        self.chon(d["quan_nhan_id"])
        self.duong.setValue(d["ngay_duong"])
        self._tu_dat = True
        dat_ngay(self.tu, ngay(d["tu_ngay"]))
        dat_ngay(self.den, ngay(d["den_ngay"]))
        self._tu_dat = False
        self.gio_di.setTime(QTime.fromString(d["gio_di"], "HH:mm"))
        self.gio_ve.setTime(QTime.fromString(d["gio_ve"], "HH:mm"))
        for o, v in ((self.noi, d["noi_nghi"]), (self.sdt, d["so_dien_thoai"])):
            o.setText(v)
        self.ly_do.setCurrentText(d["ly_do"])
        self.phuong_tien.setCurrentText(d["phuong_tien"])
        self.tieu_de.tieu_de.setText(f"Sửa đợt nghỉ {d['ma']}")
        self.tieu_de.mo_ta.setText("Gia hạn thì đổi ngày về, rồi bấm Lưu thay đổi.")
        self.nut_gui.setText(" Lưu thay đổi")
        self.nut_thoi.show()
        self._xem()

    def bo_sua(self) -> None:
        if self.dang_sua:
            self.dang_sua = None
            self.duong.setValue(0)
            self.bo_chon()
            self._doi_loai()
        self.tieu_de.tieu_de.setText(self.TIEU_DE)
        self.tieu_de.mo_ta.setText(self.MO_TA)
        self.nut_gui.setText(" Ghi vào sổ")
        self.nut_thoi.hide()

    def gui(self) -> None:
        sua = self.dang_sua
        try:
            if sua:
                self.kho.sua_don(sua, self._du_lieu())
                don_id = sua
            else:
                don_id = self.kho.dang_ky(self._du_lieu())
        except ValueError as loi:
            bao_loi(self, "Chưa ghi được", str(loi))
            return
        d = self.kho.don(don_id)
        thong_bao(self, "thanh_cong", "Đã lưu thay đổi" if sua else "Đã ghi vào sổ",
                  f"{d['ho_ten']}, {danh_muc.LOAI_NGHI[d['loai']].lower()} {khoang(d['tu_ngay'], d['den_ngay'])}.")
        if don_id in self.vua_nhap:
            self.vua_nhap.remove(don_id)
        self.vua_nhap.insert(0, don_id)
        self.bo_sua()
        self.bo_chon()
        self._ve_vua_nhap()
        self.da_doi.emit()

    def _ve_vua_nhap(self) -> None:
        don_sach(self.ds_vua)
        self.the_vua.setVisible(bool(self.vua_nhap))
        for i in self.vua_nhap[:4]:
            d = self.kho.don(i)
            w = DongDon(d, khoang(d["tu_ngay"], d["den_ngay"]))
            w.bam.connect(self._mo_don)
            self.ds_vua.addWidget(w)

    def _mo_don(self, don_id: int) -> None:
        hop = ChiTietDon(self, self.kho, don_id)
        hop.da_doi.connect(self.da_doi)
        hop.sua.connect(self.sua)
        hop.exec()
        self._ve_vua_nhap()
        self._xem()

    def lam_moi(self) -> None:
        if self.qn:
            q = self.kho.quan_nhan(self.qn["id"])
            self.qn = q if q["dang_cong_tac"] else None
            if not self.qn:
                self.bo_chon()
        self._ve_vua_nhap()
        self._xem()
        if not self.qn:
            self.tim.setFocus()
