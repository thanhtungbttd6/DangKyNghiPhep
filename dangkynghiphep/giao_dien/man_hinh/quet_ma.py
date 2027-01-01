"""Màn Quét mã QR: quét thẻ cá nhân để đăng ký, quét giấy nghỉ để ghi đi, ghi về; mở trạm đăng ký bằng điện thoại."""

from __future__ import annotations

from datetime import date

from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QFont, QImage, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from dangkynghiphep.bao_cao import ma_qr
from dangkynghiphep.dich_vu.tram_dien_thoai import TramDienThoai
from dangkynghiphep.giao_dien import bieu_tuong
from dangkynghiphep.giao_dien.chu_de import M, phong
from dangkynghiphep.giao_dien.do_hoa import ThanhPhep
from dangkynghiphep.giao_dien.don_nghi import TONG_LOAI, ChiTietDon, DongDon, chip_trang_thai, ghi_di_ve
from dangkynghiphep.giao_dien.hieu_ung import thong_bao
from dangkynghiphep.giao_dien.hop_thoai import bao_loi
from dangkynghiphep.giao_dien.man_hinh.co_so import ManHinh, chip_hinh, chu_cai, don_sach, nhan, o_chu
from dangkynghiphep.giao_dien.may_quet import MayQuet
from dangkynghiphep.giao_dien.thanh_phan import The, nut
from dangkynghiphep.nghiep_vu import danh_muc
from dangkynghiphep.nghiep_vu.thoi_gian import khoang, viet_thu

DAM = QFont.Weight.DemiBold


class KhungCamera(QWidget):
    """Khung ngắm: hình camera (soi gương) hoặc hình minh hoạ khi chưa bật."""

    def __init__(self):
        super().__init__()
        self.setFixedHeight(300)
        self.hinh: QImage | None = None

    def dat(self, hinh: QImage | None) -> None:
        self.hinh = hinh
        self.update()

    def paintEvent(self, _e):  # noqa: N802
        p = QPainter(self)
        p.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform)
        duong = QPainterPath()
        duong.addRoundedRect(QRectF(self.rect()), 14, 14)
        p.setClipPath(duong)
        r, c = self.width(), self.height()
        p.fillRect(self.rect(), M.q(M.CHU if self.hinh else M.LAM_NHAT_2))
        if self.hinh:
            a = self.hinh.flipped(Qt.Orientation.Horizontal).scaled(
                r, c, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
            p.drawImage((r - a.width()) // 2, (c - a.height()) // 2, a)
        canh = 180
        o = QRectF((r - canh) / 2, (c - canh) / 2 - (0 if self.hinh else 16), canh, canh)
        if not self.hinh:
            p.drawPixmap(round(o.center().x() - 42), round(o.center().y() - 42), bieu_tuong.anh("qr-code", M.LAM_VIEN, 84, net=1.6))
            p.setPen(M.q(M.CHU_PHU))
            p.setFont(phong(13.5))
            p.drawText(QRectF(0, o.bottom() + 10, r, 24), Qt.AlignmentFlag.AlignCenter, "Bật camera rồi đưa thẻ hoặc giấy nghỉ vào khung")
        p.setPen(QPen(M.q(M.THE if self.hinh else M.LAM), 5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        d = 30
        for x, y, dx, dy in ((o.left(), o.top(), d, d), (o.right(), o.top(), -d, d), (o.left(), o.bottom(), d, -d),
                             (o.right(), o.bottom(), -d, -d)):
            p.drawLine(int(x), int(y), int(x + dx), int(y))
            p.drawLine(int(x), int(y), int(x), int(y + dy))
        p.end()


class ManHinhQuetMa(ManHinh):
    TIEU_DE = "Quét mã QR"
    MO_TA = "Quét thẻ cá nhân để đăng ký nghỉ. Quét giấy nghỉ để ghi giờ đi, giờ về."
    _co_don = Signal(int)           # trạm điện thoại báo từ luồng khác

    def __init__(self, kho):
        super().__init__(kho)
        self.may: MayQuet | None = None
        self.tram = TramDienThoai(kho.duong_dan, self._co_don.emit)
        self._co_don.connect(self._don_tu_dien_thoai)
        self.ma_dang_xem = ""
        h = QHBoxLayout()
        h.setSpacing(16)
        t = The()
        self.khung = KhungCamera()
        t.noi_dung.addWidget(self.khung)
        b = QHBoxLayout()
        b.setSpacing(10)
        self.nut_cam = nut("Bật camera", "chinh", "camera")
        self.nut_cam.clicked.connect(self._bat_tat)
        b.addWidget(self.nut_cam)
        self.o_ma = o_chu("Hoặc gõ mã rồi nhấn Enter")
        self.o_ma.addAction(bieu_tuong.icon("keyboard", M.CHU_MO, 18), self.o_ma.ActionPosition.LeadingPosition)
        self.o_ma.returnPressed.connect(self._go_ma)
        b.addWidget(self.o_ma, 1)
        t.noi_dung.addLayout(b)
        h.addWidget(t, 1)
        self.the_kq = The()
        self.kq = QVBoxLayout()
        self.kq.setSpacing(12)
        self.the_kq.noi_dung.addLayout(self.kq)
        self.the_kq.noi_dung.addStretch(1)
        h.addWidget(self.the_kq, 1)
        self.than.addLayout(h)

        t = The()
        h = QHBoxLayout()
        h.setSpacing(20)
        self.qr = QLabel()
        self.qr.setFixedSize(190, 190)
        self.qr.setAlignment(Qt.AlignmentFlag.AlignCenter)
        h.addWidget(self.qr)
        c = QVBoxLayout()
        c.setSpacing(8)
        c.addStretch(1)
        c.addWidget(nhan("Đăng ký bằng điện thoại", 17, QFont.Weight.Bold))
        self.chu_tram = nhan("", 14, mau=M.CHU_PHU, xuong_dong=True)
        c.addWidget(self.chu_tram)
        self.nut_tram = nut("Mở trạm đăng ký", "phu", "smartphone")
        self.nut_tram.clicked.connect(self._tram)
        c.addWidget(self.nut_tram, 0, Qt.AlignmentFlag.AlignLeft)
        c.addStretch(1)
        h.addLayout(c, 1)
        t.noi_dung.addLayout(h)
        self.than.addWidget(t)
        self.than.addStretch(1)
        self._ve_tram("")
        self._cho_quet()

    def lam_moi(self) -> None:
        self.o_ma.setFocus()
        if self.ma_dang_xem:
            self.xem_ma(self.ma_dang_xem)

    def hideEvent(self, e):  # noqa: N802 – rời màn thì tắt camera
        self.tat_camera()
        super().hideEvent(e)

    def dong(self) -> None:
        self.tat_camera()
        self.tram.tat()

    # ---------- camera ----------
    def _bat_tat(self) -> None:
        if self.may:
            self.tat_camera()
            return
        self.may = MayQuet(parent=self)
        self.may.hinh.connect(self.khung.dat)
        self.may.ma.connect(self.xem_ma)
        self.may.loi.connect(self._loi_camera)
        self.may.start()
        self.nut_cam.setText(" Tắt camera")
        self.nut_cam.setIcon(bieu_tuong.icon("camera-off", M.THE, 16))

    def tat_camera(self) -> None:
        if self.may:
            may, self.may = self.may, None
            may.hinh.disconnect()
            may.dung()
            may.deleteLater()
        self.khung.dat(None)
        self.nut_cam.setText(" Bật camera")
        self.nut_cam.setIcon(bieu_tuong.icon("camera", M.THE, 16))

    def _loi_camera(self, chu: str) -> None:
        self.tat_camera()
        thong_bao(self, "canh_bao", "Camera", chu)

    def _go_ma(self) -> None:
        ma = self.o_ma.text()
        self.o_ma.clear()
        if ma.strip():
            self.xem_ma(ma)

    # ---------- kết quả quét ----------
    def _cho_quet(self) -> None:
        self.ma_dang_xem = ""
        don_sach(self.kq)
        self.kq.addWidget(nhan("Kết quả quét", 15, DAM))
        for ten, tong, dau, chu in (
                ("id-card", "lam", "Thẻ cá nhân", "Hiện số ngày phép còn lại và nút Đăng ký nghỉ."),
                ("log-out", "ngoc", "Giấy nghỉ, lúc đi", "Ghi giờ rời đơn vị."),
                ("log-in", "xanh", "Giấy nghỉ, lúc về", "Ghi giờ trở về, báo nếu về muộn.")):
            h = QHBoxLayout()
            h.setSpacing(12)
            h.addWidget(chip_hinh(ten, tong))
            c = QVBoxLayout()
            c.setSpacing(1)
            c.addWidget(nhan(dau, 14, DAM))
            c.addWidget(nhan(chu, 13, mau=M.CHU_PHU, xuong_dong=True))
            h.addLayout(c, 1)
            self.kq.addLayout(h)
        self.kq.addWidget(nhan("Mã quân nhân có dạng QN0012, mã giấy nghỉ có dạng P27-0012 hoặc T27-0012.", 12.5, mau=M.CHU_PHU,
                               xuong_dong=True))

    def xem_ma(self, ma: str) -> None:
        ma = ma.strip().upper()
        don = self.kho.don_theo_ma(ma)
        qn = None if don else self.kho.quan_nhan_theo_ma(ma)
        if not don and not qn:
            thong_bao(self, "canh_bao", "Không nhận ra mã này", "Hãy quét thẻ QR cá nhân hoặc giấy nghỉ do phần mềm in.")
            self._cho_quet()
            return
        self.ma_dang_xem = ma
        don_sach(self.kq)
        self._ve_don(don) if don else self._ve_nguoi(qn)

    def _dau(self, ten: str, phu: str, tong: str) -> QHBoxLayout:
        h = QHBoxLayout()
        h.setSpacing(14)
        h.addWidget(chu_cai(ten, 56, tong))
        c = QVBoxLayout()
        c.setSpacing(1)
        c.addWidget(nhan(ten, 19, QFont.Weight.Bold))
        c.addWidget(nhan(phu, 13.5, mau=M.CHU_PHU, xuong_dong=True))
        h.addLayout(c, 1)
        return h

    def _ve_don(self, d: dict) -> None:
        h = self._dau(d["ho_ten"], f"{d['chuc_vu']}, {d['don_vi']}", TONG_LOAI[d["loai"]])
        h.addWidget(chip_trang_thai(d, self.kho), 0, Qt.AlignmentFlag.AlignTop)
        self.kq.addLayout(h)
        self.kq.addWidget(nhan(f"{danh_muc.LOAI_NGHI[d['loai']]} {khoang(d['tu_ngay'], d['den_ngay'])}", 17, DAM))
        self.kq.addWidget(nhan(f"Hẹn về {d['gio_ve']}, {viet_thu(d['den_ngay'])}. Nghỉ tại {d['noi_nghi']}.", 13.5, mau=M.CHU_PHU, xuong_dong=True))
        if d["trang_thai"] in ("da_duyet", "dang_nghi"):
            di = d["trang_thai"] == "da_duyet"
            b = nut("Ghi rời đơn vị" if di else "Ghi đã về đơn vị", "chinh", "log-out" if di else "log-in")
            b.setMinimumHeight(52)
            b.clicked.connect(lambda: self._ghi(d))
            self.kq.addWidget(b)
        elif d["trang_thai"] in danh_muc.CHO_DUYET:
            self.kq.addWidget(nhan("Đơn này chưa được duyệt, chưa thể rời đơn vị.", 14, DAM, M.HO_PHACH, True))
        b = nut("Xem chi tiết", "nhe", "eye")
        b.clicked.connect(lambda: self._mo(d["id"]))
        self.kq.addWidget(b, 0, Qt.AlignmentFlag.AlignLeft)

    def _ve_nguoi(self, q: dict) -> None:
        self.kq.addLayout(self._dau(q["ho_ten"], f"{q['cap_bac']}, {q['chuc_vu']}, {q['don_vi']}", "lam"))
        p = self.kho.phep_nam(q, date.today().year)
        self.kq.addWidget(nhan(f"Còn {p['con']} ngày phép năm {p['nam']}", 17, DAM))
        t = ThanhPhep()
        t.dat(p)
        self.kq.addWidget(t)
        b = nut("Đăng ký nghỉ", "chinh", "calendar-plus")
        b.setMinimumHeight(52)
        b.clicked.connect(lambda: self.di_toi.emit("dang_ky", (q["id"], "qr")))
        self.kq.addWidget(b)
        for d in self.kho.cac_don((*danh_muc.CHO_DUYET, "da_duyet", "dang_nghi"), quan_nhan_id=q["id"])[:3]:
            w = DongDon(d, self.kho, f"{danh_muc.LOAI_NGHI[d['loai']]} {khoang(d['tu_ngay'], d['den_ngay'])}")
            w.bam.connect(lambda _i, x=d: self.xem_ma(x["ma"]))
            self.kq.addWidget(w)

    def _ghi(self, d: dict) -> None:
        if ghi_di_ve(self, self.kho, d):
            self.da_doi.emit()
        self.xem_ma(d["ma"])
        self.o_ma.setFocus()

    def _mo(self, don_id: int) -> None:
        hop = ChiTietDon(self, self.kho, don_id)
        hop.da_doi.connect(self.da_doi)
        hop.exec()
        self.lam_moi()

    # ---------- trạm điện thoại ----------
    def _tram(self) -> None:
        if self.tram.dang_mo:
            self.tram.tat()
            self._ve_tram("")
            return
        try:
            self._ve_tram(self.tram.mo())
        except ValueError as loi:
            bao_loi(self, "Chưa mở được trạm", str(loi))

    def _ve_tram(self, dia_chi: str) -> None:
        if dia_chi:
            self.qr.setPixmap(ma_qr.anh(dia_chi, 172))
            self.qr.setStyleSheet(f"border: 2px solid {M.NGOC}; border-radius: 12px; background: white;")
            self.chu_tram.setText(f"Trạm đang mở. Nối điện thoại vào cùng Wi-Fi với máy tính này, mở camera điện thoại, quét mã bên "
                                  f"trái.\nNếu không quét được, gõ vào trình duyệt: {dia_chi}\nNếu điện thoại không mở được trang, hãy "
                                  "bấm Cho phép (Allow) ở hộp hỏi của Windows trên máy tính.")
        else:
            self.qr.setPixmap(bieu_tuong.anh("smartphone", M.NGOC, 72, net=1.4))
            self.qr.setStyleSheet(f"border: none; border-radius: 12px; background: {M.NGOC_NHAT};")
            self.chu_tram.setText("Mọi người tự đăng ký trên điện thoại của mình qua Wi-Fi nội bộ của đơn vị. Cần mã quân nhân và năm "
                                  "sinh. Đơn gửi lên vẫn chờ chỉ huy duyệt. Chỉ mở khi cần, xong thì tắt.")
        self.nut_tram.setText(" Tắt trạm đăng ký" if dia_chi else " Mở trạm đăng ký")

    def _don_tu_dien_thoai(self, don_id: int) -> None:
        d = self.kho.don(don_id)
        thong_bao(self, "thong_tin", "Có đơn mới từ điện thoại", f"{d['ho_ten']}, {danh_muc.LOAI_NGHI[d['loai']].lower()} "
                                                                f"{khoang(d['tu_ngay'], d['den_ngay'])}.")
        self.da_doi.emit()
