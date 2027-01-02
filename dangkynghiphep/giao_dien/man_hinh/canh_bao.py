"""Màn Cảnh báo: mọi việc cần để ý, xếp theo mức gấp; bên phải là hạn nghỉ hết phép năm."""

from __future__ import annotations

from datetime import date, datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QFrame, QHBoxLayout, QSizePolicy, QVBoxLayout, QWidget

from dangkynghiphep.giao_dien.chu_de import M
from dangkynghiphep.giao_dien.do_hoa import ThanhPhep
from dangkynghiphep.giao_dien.don_nghi import ChiTietDon, ghi_ve
from dangkynghiphep.giao_dien.man_hinh.co_so import ManHinh, chip_hinh, don_sach, nhan
from dangkynghiphep.giao_dien.thanh_phan import The, TrangThaiTrong, nut
from dangkynghiphep.nghiep_vu import phep, thong_ke
from dangkynghiphep.nghiep_vu.canh_bao import NHOM, CanhBao

DAM = QFont.Weight.DemiBold
MOT_NHOM = 8


class DongCanhBao(QFrame):
    """Một cảnh báo: hình theo nhóm, tên, việc cần để ý; người đang nghỉ có nút ghi đã về ngay tại dòng."""

    mo = Signal(object)         # CanhBao
    ve = Signal(object)

    def __init__(self, c: CanhBao, gon: bool = False):
        """``gon``: chỗ hẹp (màn Tổng quan), bỏ tên đơn vị, chữ dài thì xuống dòng."""
        super().__init__()
        self.c = c
        _, tong, hinh = NHOM[c.loai]
        self.setObjectName("dongCanhBao")
        self.co_mo = bool(c.don or c.quan_nhan_id)
        re = f"QFrame#dongCanhBao:hover {{ background: {M.LAM_NHAT_2}; }}" if self.co_mo else ""
        self.setStyleSheet(f"QFrame#dongCanhBao {{ border: none; border-radius: 11px; background: transparent; }}{re}")
        h = QHBoxLayout(self)
        h.setContentsMargins(8, 7, 8, 7)
        h.setSpacing(12)
        h.addWidget(chip_hinh(hinh, tong, 40))
        cot = QVBoxLayout()
        cot.setSpacing(1)
        chu = c.chu.partition(". ")[2] or c.chu if gon and c.don else c.chu
        for n in (nhan(c.ten, 14, DAM), nhan(chu, 12.5, mau=M.CHU_PHU, xuong_dong=gon)):
            co = QSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred if n.wordWrap() else QSizePolicy.Policy.Fixed)
            co.setHeightForWidth(n.wordWrap())
            n.setSizePolicy(co)
            n.setToolTip(c.chu)
            cot.addWidget(n)
        h.addLayout(cot, 1)
        if c.don and c.don["trang_thai"] == "dang_nghi":
            b = nut("Ghi đã về", "", "log-in")
            b.clicked.connect(lambda: self.ve.emit(c))
            h.addWidget(b)
        if self.co_mo:
            self.setCursor(Qt.CursorShape.PointingHandCursor)

    def mouseReleaseEvent(self, e):  # noqa: N802
        if self.co_mo and e.button() == Qt.MouseButton.LeftButton and self.rect().contains(e.position().toPoint()):
            self.mo.emit(self.c)


class ManHinhCanhBao(ManHinh):
    TIEU_DE = "Cảnh báo"
    MO_TA = "Ai hết hạn nghỉ, đơn vị nào sắp vắng đông, ai còn phép khi sắp hết năm."

    def __init__(self, kho):
        super().__init__(kho, rong_ben=348)
        self.mo_rong: set[str] = set()
        self.ds = QVBoxLayout()
        self.ds.setSpacing(16)
        self.than.addLayout(self.ds)
        self.than.addStretch(1)
        t = The("Hạn nghỉ hết phép năm")
        self.con_ngay = nhan("", 24, QFont.Weight.ExtraBold)
        t.noi_dung.addWidget(self.con_ngay)
        self.thanh = ThanhPhep()
        t.noi_dung.addWidget(self.thanh)
        self.chu = nhan("", 13, mau=M.CHU_PHU, xuong_dong=True)
        t.noi_dung.addWidget(self.chu)
        self.ben.addWidget(t)
        t = The("Còn nhiều phép nhất")
        self.nhieu = QVBoxLayout()
        self.nhieu.setSpacing(2)
        t.noi_dung.addLayout(self.nhieu)
        b = nut("Xem tất cả", "nhe", "chart-column")
        b.clicked.connect(lambda: self.di_toi.emit("thong_ke", None))
        t.noi_dung.addWidget(b, 0, Qt.AlignmentFlag.AlignLeft)
        self.ben.addWidget(t)
        self.ben.addStretch(1)

    def lam_moi(self) -> None:
        don_sach(self.ds)
        ds = self.kho.tong_quan(datetime.now())["canh_bao"]
        for loai, (ten, _, _) in NHOM.items():
            nhom = [c for c in ds if c.loai == loai]
            if not nhom:
                continue
            t = The(f"{ten}  {len(nhom)}", le=16)
            cot = QVBoxLayout()
            cot.setSpacing(0)
            for c in nhom if loai in self.mo_rong else nhom[:MOT_NHOM]:
                w = DongCanhBao(c)
                w.mo.connect(self._mo)
                w.ve.connect(self._ve)
                cot.addWidget(w)
            t.noi_dung.addLayout(cot)
            if len(nhom) > MOT_NHOM and loai not in self.mo_rong:
                b = nut(f"Xem thêm {len(nhom) - MOT_NHOM}", "nhe", "chevron-down")
                b.clicked.connect(lambda _=False, x=loai: self._them(x))
                t.noi_dung.addWidget(b, 0, Qt.AlignmentFlag.AlignHCenter)
            self.ds.addWidget(t)
        if not ds:
            t = The()
            t.noi_dung.addWidget(TrangThaiTrong("circle-check", "Không có gì cần chú ý", "Khi có người sắp hết hạn nghỉ, quá hạn chưa về hoặc "
                                                "đơn vị sắp vắng đông, phần mềm sẽ báo ở đây."))
            self.ds.addWidget(t)
        self._phep_nam()

    def _phep_nam(self) -> None:
        hom_nay, cd = date.today(), self.kho.cai_dat
        don = self.kho.cac_don()
        nguoi = []
        for q in self.kho.cac_quan_nhan():
            tc = phep.tieu_chuan(q["nhap_ngu"], q["cong_them"], hom_nay.year, cd)
            nguoi.append((tc - thong_ke.da_dung(q["id"], hom_nay.year, don, cd, True), tc, q))
        nguoi.sort(key=lambda n: -n[0])
        con_ngay = (date(hom_nay.year, 12, 31) - hom_nay).days
        self.con_ngay.setText(f"Còn {con_ngay} ngày" if con_ngay else "Hôm nay là hạn cuối")
        tong, con = sum(n[1] for n in nguoi), sum(n[0] for n in nguoi)
        self.thanh.dat({"tieu_chuan": tong, "da_dung": tong - con, "dang_cho": 0})
        self.chu.setText(f"Tính đến 31/12/{hom_nay.year}. Toàn đơn vị đã nghỉ và đã xếp lịch {tong - con} trên {tong} ngày phép, "
                         f"{sum(n[0] > 0 for n in nguoi)} đồng chí còn phép. " +
                         ("Đang nhắc từng người." if hom_nay.month >= cd.nhac_phep_tu_thang else f"Từ tháng {cd.nhac_phep_tu_thang} sẽ nhắc từng người."))
        don_sach(self.nhieu)
        for c, tc, q in nguoi[:6]:
            if c <= 0:
                break
            w = QWidget()
            h = QHBoxLayout(w)
            h.setContentsMargins(0, 4, 0, 4)
            h.addWidget(nhan(q["ho_ten"], 13.5, DAM), 1)
            h.addWidget(nhan(f"{c} / {tc} ngày", 13, mau=M.CHU_PHU))
            self.nhieu.addWidget(w)
        if not nguoi or nguoi[0][0] <= 0:
            self.nhieu.addWidget(nhan("Không còn ai có phép chưa nghỉ." if nguoi else "Chưa có quân nhân nào.", 13, mau=M.CHU_PHU, xuong_dong=True))

    def _them(self, loai: str) -> None:
        self.mo_rong.add(loai)
        self.lam_moi()

    def _mo(self, c: CanhBao) -> None:
        mo_canh_bao(self, c)

    def _ve(self, c: CanhBao) -> None:
        if ghi_ve(self, self.kho, c.don):
            self.lam_moi()
            self.da_doi.emit()


def mo_canh_bao(man: ManHinh, c: CanhBao) -> None:
    """Bấm vào một cảnh báo: mở đợt nghỉ, hoặc mở hồ sơ người còn phép."""
    if not c.don:
        man.di_toi.emit("quan_nhan", c.quan_nhan_id)
        return
    hop = ChiTietDon(man, man.kho, c.don["id"])
    hop.da_doi.connect(man.da_doi)
    hop.sua.connect(lambda i: man.di_toi.emit("sua", i))
    hop.exec()
    man.lam_moi()
