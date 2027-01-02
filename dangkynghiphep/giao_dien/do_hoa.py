"""Hình tự vẽ: bảng hiệu đầu trang, vòng quân số, lịch nghỉ dạng dải, biểu đồ, thanh các bước của đợt nghỉ.

Màu theo loại nghỉ cố định ở mọi hình: nghỉ phép lam coban, tranh thủ ngọc lam. Chữ luôn dùng màu chữ, không dùng màu hình.
"""

from __future__ import annotations

import math
from datetime import date, timedelta

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QFont, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QHBoxLayout, QLabel, QSizePolicy, QToolTip, QWidget

from dangkynghiphep.giao_dien import bieu_tuong
from dangkynghiphep.giao_dien.chu_de import MAU_LOAI, M, phong, phong_tieu_de
from dangkynghiphep.nghiep_vu import danh_muc
from dangkynghiphep.nghiep_vu.thoi_gian import khoang, ngay

GIUA = Qt.AlignmentFlag.AlignCenter
TRAI = Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft
PHAI = Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight
DAM, VUA = QFont.Weight.DemiBold, QFont.Weight.Medium


def _but(w: QWidget) -> QPainter:
    p = QPainter(w)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    return p


def _cat(p: QPainter, chu: str, rong: float) -> str:
    return p.fontMetrics().elidedText(chu, Qt.TextElideMode.ElideRight, int(rong))


class BangHieu(QWidget):
    """Bảng hiệu đầu màn Tổng quan: nền lam, đường bình độ, dãy núi và con đường về nhà."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setFixedHeight(184)
        self.nho = self.lon = self.phu = ""

    def dat(self, nho: str, lon: str, phu: str) -> None:
        self.nho, self.lon, self.phu = nho, lon, phu
        self.update()

    def paintEvent(self, _e):  # noqa: N802
        p = _but(self)
        r, c = self.width(), self.height()
        khung = QPainterPath()
        khung.addRoundedRect(QRectF(0, 0, r, c), 20, 20)
        p.setClipPath(khung)
        nen = QLinearGradient(0, 0, r, c)
        nen.setColorAt(0, M.q(M.LAM_TOI))
        nen.setColorAt(0.55, M.q(M.LAM_DAM))
        nen.setColorAt(1, M.q(M.LAM))
        p.fillRect(self.rect(), nen)
        # đường bình độ như trên bản đồ quân sự
        p.setBrush(Qt.BrushStyle.NoBrush)
        tam = QPointF(r * 0.80, c * 0.30)
        for i in range(1, 12):
            duong, bk = QPainterPath(), 24 + i * 25
            for k in range(73):
                goc = math.radians(k * 5)
                b = bk * (1 + 0.13 * math.sin(3 * goc + i * 0.35) + 0.07 * math.cos(5 * goc - i * 0.2))
                d = QPointF(tam.x() + b * 1.5 * math.cos(goc), tam.y() + b * math.sin(goc))
                duong.lineTo(d) if k else duong.moveTo(d)
            p.setPen(QPen(M.q(M.THE, 46 if i % 4 == 0 else 24), 1.4 if i % 4 == 0 else 1))
            p.drawPath(duong)
        # hai lớp núi
        p.setPen(Qt.PenStyle.NoPen)
        for dinh, mau in (((0.50, 1.0), (0.60, 0.66), (0.66, 0.78), (0.76, 0.48), (0.85, 0.74), (0.92, 0.60), (1.0, 0.76)), M.q(M.LAM_VIEN, 46)), \
                         (((0.46, 1.0), (0.57, 0.84), (0.66, 0.92), (0.78, 0.70), (0.90, 0.90), (1.0, 0.80)), M.q(M.LAM_TOI, 150)):
            nui = QPainterPath(QPointF(r * dinh[0][0], c))
            for x, y in dinh:
                nui.lineTo(r * x, c * y)
            nui.lineTo(r, c)
            p.setBrush(mau)
            p.drawPath(nui)
        # con đường từ doanh trại về nhà
        dau, cuoi = QPointF(r * 0.57, c * 0.80), QPointF(r * 0.90, c * 0.36)
        duong = QPainterPath(dau)
        duong.cubicTo(QPointF(r * 0.68, c * 0.98), QPointF(r * 0.74, c * 0.34), cuoi)
        but = QPen(M.q(M.NGOC_VUA), 3, Qt.PenStyle.CustomDashLine, Qt.PenCapStyle.RoundCap)
        but.setDashPattern([0.1, 3])
        p.setPen(but)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(duong)
        p.setPen(Qt.PenStyle.NoPen)
        for d, ten, nen_o, mau in ((dau, "shield", M.THE, M.LAM_DAM), (cuoi, "house", M.NGOC, M.THE)):
            p.setBrush(M.q(nen_o))
            p.drawEllipse(d, 21, 21)
            p.drawPixmap(QPointF(d.x() - 11, d.y() - 11), bieu_tuong.anh(ten, mau, 22, net=2))
        # chữ
        rong = r * 0.52 - 30
        p.setPen(M.q(M.THE, 215))
        p.setFont(phong(14, DAM))
        p.drawText(QRectF(30, 22, rong, 22), TRAI, self.nho)
        p.setPen(M.q(M.THE))
        p.setFont(phong_tieu_de(28))
        p.drawText(QRectF(30, 46, rong, 42), TRAI, _cat(p, self.lon, rong))
        p.setPen(M.q(M.THE, 225))
        p.setFont(phong(14))
        p.drawText(QRectF(30, 88, rong, 24), TRAI, _cat(p, self.phu, rong))
        p.end()


class VongQuanSo(QWidget):
    """Vòng tròn có mặt / vắng, số to ở giữa."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setFixedSize(176, 176)
        self.tong = self.co_mat = 0

    def dat(self, co_mat: int, tong: int) -> None:
        self.co_mat, self.tong = co_mat, tong
        self.setAccessibleName(f"Có mặt {co_mat} trên {tong} đồng chí")
        self.update()

    def paintEvent(self, _e):  # noqa: N802
        p = _but(self)
        o = QRectF(12, 12, self.width() - 24, self.height() - 24)
        p.setPen(QPen(M.q(M.VIEN), 15))
        p.drawEllipse(o)
        if self.co_mat:
            phan = self.co_mat / self.tong
            but = QPen(M.q(M.LAM), 15)
            but.setCapStyle(Qt.PenCapStyle.RoundCap if phan < 1 else Qt.PenCapStyle.FlatCap)
            p.setPen(but)
            p.drawArc(o, 90 * 16, round(-360 * 16 * phan))
        p.setPen(M.q(M.CHU))
        p.setFont(phong_tieu_de(40))
        p.drawText(QRectF(0, 46, self.width(), 50), GIUA, str(self.co_mat))
        p.setPen(M.q(M.CHU_PHU))
        p.setFont(phong(13, DAM))
        p.drawText(QRectF(0, 96, self.width(), 20), GIUA, f"có mặt / {self.tong}")
        p.end()


class LichNghi(QWidget):
    """Lịch nghỉ dạng dải: mỗi hàng một đồng chí, mỗi cột một ngày. Bấm vào dải để mở đơn."""

    bam = Signal(int)
    HANG, DAU, TEN = 38, 46, 196

    def __init__(self, trong: str = "Không có đồng chí nào nghỉ trong những ngày này.", parent: QWidget | None = None):
        super().__init__(parent)
        self._trong = trong
        self.setMouseTracking(True)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.dat([], date.today(), 14, date.today())

    def dat(self, cac_don: list[dict], tu: date, so_ngay: int, hom_nay: date) -> None:
        self.tu, self.so_ngay, self.hom_nay = tu, so_ngay, hom_nay
        den = tu + timedelta(so_ngay - 1)
        nguoi: dict[int, list[dict]] = {}
        for d in sorted(cac_don, key=lambda d: (d["tu_ngay"], d["id"])):
            if ngay(d["tu_ngay"]) <= den and ngay(d["den_ngay"]) >= tu:
                nguoi.setdefault(d["quan_nhan_id"], []).append(d)
        self.hang = list(nguoi.values())
        self.setFixedHeight(self.DAU + max(2, len(self.hang)) * self.HANG + 4)
        self.update()

    def _cot(self) -> float:
        return (self.width() - self.TEN) / self.so_ngay

    def _dai(self) -> list[tuple[QRectF, dict]]:
        kq, cot = [], self._cot()
        for i, ds in enumerate(self.hang):
            for d in ds:
                a = max(0, (ngay(d["tu_ngay"]) - self.tu).days)
                b = min(self.so_ngay, (ngay(d["den_ngay"]) - self.tu).days + 1)
                kq.append((QRectF(self.TEN + a * cot + 2, self.DAU + i * self.HANG + 7, (b - a) * cot - 4, self.HANG - 14), d))
        return kq

    def paintEvent(self, _e):  # noqa: N802
        p = _but(self)
        cot, cao = self._cot(), self.height()
        buoc = max(1, math.ceil(26 / cot))
        for i in range(self.so_ngay):
            d = self.tu + timedelta(i)
            x = self.TEN + i * cot
            if d == self.hom_nay:
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(M.q(M.LAM_NHAT))
                p.drawRoundedRect(QRectF(x, 0, cot, cao), 8, 8)
            elif d.weekday() >= 5:
                p.fillRect(QRectF(x, self.DAU, cot, cao - self.DAU), M.q(M.NEN_PHU))
            if i % buoc and d != self.hom_nay:
                continue
            o = QRectF(x - 8, 3, cot + 16, 18)
            p.setPen(M.q(M.LAM_DAM if d == self.hom_nay else M.CHU_MO))
            p.setFont(phong(11, DAM))
            p.drawText(o, GIUA, "CN" if d.weekday() == 6 else f"T{d.weekday() + 2}")
            p.setPen(M.q(M.LAM_DAM if d == self.hom_nay else M.CHU))
            p.setFont(phong(13, DAM))
            p.drawText(o.translated(0, 18), GIUA, f"{d.day}/{d.month}" if d.day == 1 or i == 0 else str(d.day))
        if not self.hang:
            p.setPen(M.q(M.CHU_PHU))
            p.setFont(phong(14))
            p.drawText(QRectF(0, self.DAU, self.width(), cao - self.DAU), GIUA, self._trong)
        for i, ds in enumerate(self.hang):
            y = self.DAU + i * self.HANG
            p.setPen(M.q(M.VIEN))
            p.drawLine(QPointF(0, y), QPointF(self.width(), y))
            p.setPen(M.q(M.CHU))
            p.setFont(phong(13, DAM))
            p.drawText(QRectF(2, y, self.TEN - 56, self.HANG), TRAI, _cat(p, ds[0]["ho_ten"], self.TEN - 58))
            p.setPen(M.q(M.CHU_MO))
            p.setFont(phong(12))
            p.drawText(QRectF(self.TEN - 52, y, 42, self.HANG), PHAI, _cat(p, ds[0]["ky_hieu"] or ds[0]["don_vi"], 42))
        for o, d in self._dai():
            mau, cho = MAU_LOAI[d["loai"]], d["trang_thai"] in danh_muc.CHO_DUYET
            p.setPen(QPen(M.q(mau), 1.4, Qt.PenStyle.DashLine) if cho else Qt.PenStyle.NoPen)
            p.setBrush(M.q(mau, 28 if cho else 110 if d["trang_thai"] == "da_ve" else 255))
            p.drawRoundedRect(o, 8, 8)
            p.setPen(M.q(M.CHU if cho or d["trang_thai"] == "da_ve" else M.THE))
            p.setFont(phong(12, DAM))
            chu = d["noi_nghi"]
            if p.fontMetrics().horizontalAdvance(chu) < o.width() - 16:
                p.drawText(o.adjusted(9, 0, -6, 0), TRAI, chu)
        p.end()

    def _tai(self, e) -> dict | None:
        return next((d for o, d in self._dai() if o.adjusted(-2, -6, 2, 6).contains(e.position())), None)

    def mouseMoveEvent(self, e):  # noqa: N802
        d = self._tai(e)
        self.setCursor(Qt.CursorShape.PointingHandCursor if d else Qt.CursorShape.ArrowCursor)
        if d:
            QToolTip.showText(e.globalPosition().toPoint(), f"{d['ho_ten']}, {d['don_vi']}\n{danh_muc.LOAI_NGHI[d['loai']]} "
                              f"{khoang(d['tu_ngay'], d['den_ngay'])}\n{danh_muc.TRANG_THAI[d['trang_thai']][0]}", self)
        else:
            QToolTip.hideText()

    def mouseReleaseEvent(self, e):  # noqa: N802
        d = self._tai(e)
        if d and e.button() == Qt.MouseButton.LeftButton:
            self.bam.emit(d["id"])


class ChuGiai(QWidget):
    """Chú giải màu: ``[(nhãn, mã màu, nét đứt?)]``."""

    def __init__(self, muc: list[tuple], parent: QWidget | None = None):
        super().__init__(parent)
        hang = QHBoxLayout(self)
        hang.setContentsMargins(0, 0, 0, 0)
        hang.setSpacing(7)
        for nhan, mau, *dut in muc:
            o = QLabel()
            o.setFixedSize(16, 11)
            o.setStyleSheet(f"border: 1.5px dashed {mau}; border-radius: 4px;" if dut else f"background: {mau}; border-radius: 4px;")
            hang.addWidget(o)
            n = QLabel(nhan)
            n.setFont(phong(12.5))
            n.setStyleSheet(f"color: {M.CHU_PHU};")
            hang.addWidget(n)
            hang.addSpacing(8)


CHU_GIAI_LOAI = [("Nghỉ phép", M.LAM), ("Tranh thủ", M.NGOC)]


class BieuDoThang(QWidget):
    """Cột chồng theo tháng: lượt nghỉ phép ở dưới, tranh thủ ở trên, tổng ghi trên đầu cột."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setFixedHeight(236)
        self.setMouseTracking(True)
        self.ds: list[tuple[str, int, int]] = []

    def dat(self, ds: list[tuple[str, int, int]]) -> None:
        self.ds = ds
        self.update()

    def _x(self, i: int) -> tuple[float, float]:
        o = self.width() / max(1, len(self.ds))
        rong = min(34.0, o * 0.56)
        return i * o + (o - rong) / 2, rong

    def paintEvent(self, _e):  # noqa: N802
        p = _but(self)
        day, cao = self.height() - 30, self.height() - 60
        lon = max((a + b for _, a, b in self.ds), default=0) or 1
        p.setPen(M.q(M.VIEN_DAM))
        p.drawLine(QPointF(0, day), QPointF(self.width(), day))
        for i, (thang, phep, tt) in enumerate(self.ds):
            x, rong = self._x(i)
            p.setPen(Qt.PenStyle.NoPen)
            y = float(day)
            for so, mau in ((phep, M.LAM), (tt, M.NGOC)):
                if not so:
                    continue
                h = cao * so / lon - (2 if y < day else 0)
                y -= 2 if y < day else 0
                tren = so == tt and mau == M.NGOC or not tt     # chỉ bo góc ở đầu cột
                bo = min(4.0, h / 2) if tren else 0.0
                duong = QPainterPath(QPointF(x, y))
                duong.lineTo(x, y - h + bo)
                duong.quadTo(x, y - h, x + bo, y - h)
                duong.lineTo(x + rong - bo, y - h)
                duong.quadTo(x + rong, y - h, x + rong, y - h + bo)
                duong.lineTo(x + rong, y)
                duong.closeSubpath()
                p.fillPath(duong, M.q(mau))
                y -= h
            p.setPen(M.q(M.CHU))
            p.setFont(phong(12.5, DAM))
            if phep + tt:
                p.drawText(QRectF(x - 20, y - 21, rong + 40, 18), GIUA, str(phep + tt))
            p.setPen(M.q(M.CHU_PHU))
            p.setFont(phong(12))
            t = int(thang[5:])
            p.drawText(QRectF(x - 26, day + 6, rong + 52, 20), GIUA, f"{t}/{thang[2:4]}" if t == 1 or i == 0 else f"T{t}")
        p.end()

    def mouseMoveEvent(self, e):  # noqa: N802
        i = int(e.position().x() / (self.width() / max(1, len(self.ds))))
        if 0 <= i < len(self.ds):
            t, a, b = self.ds[i]
            QToolTip.showText(e.globalPosition().toPoint(), f"Tháng {int(t[5:])}/{t[:4]}\nNghỉ phép: {a} lượt\nTranh thủ: {b} lượt", self)


class ThanhDonVi(QWidget):
    """Thanh ngang từng đơn vị: số ngày phép đã nghỉ trên tổng tiêu chuẩn."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.ds: list[dict] = []
        self.setFixedHeight(200)

    def dat(self, ds: list[dict]) -> None:
        self.ds = ds
        self.setFixedHeight(max(1, len(ds)) * 47 + 4)
        self.update()

    def paintEvent(self, _e):  # noqa: N802
        p = _but(self)
        for i, d in enumerate(self.ds):
            y, r = i * 47, self.width()
            p.setPen(M.q(M.CHU))
            p.setFont(phong(13.5, DAM))
            p.drawText(QRectF(0, y, r - 130, 24), TRAI, _cat(p, d["ten"], r - 135))
            p.setPen(M.q(M.CHU_PHU))
            p.setFont(phong(12.5))
            p.drawText(QRectF(r - 150, y, 150, 24), PHAI, f"{d['da_dung']} / {d['tieu_chuan']} ngày")
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(M.q(M.NEN))
            p.drawRoundedRect(QRectF(0, y + 27, r, 10), 5, 5)
            if d["da_dung"]:
                p.setBrush(M.q(M.LAM))
                p.drawRoundedRect(QRectF(0, y + 27, max(10, r * min(1, d["da_dung"] / (d["tieu_chuan"] or 1))), 10), 5, 5)
        p.end()


class ThanhPhep(QWidget):
    """Thanh số ngày phép của một người: đã nghỉ (đậm), đợt đang nhập (nhạt), còn lại (xám)."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setFixedHeight(12)
        self.p = {"tieu_chuan": 1, "da_dung": 0, "dang_cho": 0}
        self.them = 0

    def dat(self, p: dict, them: int = 0) -> None:
        self.p, self.them = p, them
        self.update()

    def paintEvent(self, _e):  # noqa: N802
        p = _but(self)
        r, tc = self.width(), self.p["tieu_chuan"] or 1
        khung = QPainterPath()
        khung.addRoundedRect(QRectF(0, 0, r, 12), 6, 6)
        p.setClipPath(khung)
        p.fillRect(self.rect(), M.q(M.VIEN))
        x = 0.0
        for so, mau in ((self.p["da_dung"], M.LAM), (self.p["dang_cho"] + self.them, M.LAM_VIEN)):
            w = min(r - x, r * so / tc)
            p.fillRect(QRectF(x, 0, w, 12), M.q(mau))
            x += w
        p.end()


class ThanhBuoc(QWidget):
    """Đường đi của đợt nghỉ: các chấm nối nhau. ``[(nhãn, trạng thái)]``, trạng thái: xong | dang | chua | loi."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setFixedHeight(66)
        self.buoc: list[tuple[str, str]] = []

    def dat(self, buoc: list[tuple[str, str]]) -> None:
        self.buoc = buoc
        self.update()

    def sizeHint(self) -> QSize:  # noqa: N802
        return QSize(480, 66)

    def paintEvent(self, _e):  # noqa: N802
        p = _but(self)
        n = len(self.buoc)
        if not n:
            return
        o = self.width() / n
        tam = [QPointF(o * (i + 0.5), 20) for i in range(n)]
        for i in range(n - 1):
            p.setPen(QPen(M.q(M.LAM if self.buoc[i][1] == "xong" else M.VIEN_DAM), 3))
            p.drawLine(tam[i] + QPointF(16, 0), tam[i + 1] - QPointF(16, 0))
        mau = {"xong": (M.LAM, "check", M.THE), "dang": (M.HO_PHACH_NHAT, "hourglass", M.HO_PHACH),
               "chua": (M.NEN, None, M.CHU_MO), "loi": (M.DO, "x", M.THE)}
        for i, (nhan, tt) in enumerate(self.buoc):
            nen, ten, chu = mau[tt]
            p.setPen(QPen(M.q(M.HO_PHACH if tt == "dang" else M.VIEN_DAM), 1.5) if tt in ("dang", "chua") else Qt.PenStyle.NoPen)
            p.setBrush(M.q(nen))
            p.drawEllipse(tam[i], 15, 15)
            if ten:
                p.drawPixmap(tam[i] - QPointF(8, 8), bieu_tuong.anh(ten, chu, 16, net=2.6))
            p.setPen(M.q(M.CHU if tt != "chua" else M.CHU_PHU))
            p.setFont(phong(12, DAM if tt != "chua" else VUA))
            p.drawText(QRectF(tam[i].x() - o / 2 + 2, 42, o - 4, 20), GIUA, _cat(p, nhan, o - 4))
        p.end()


class LichThangNho(QWidget):
    """Lịch tháng nhỏ, tô dải ngày nghỉ đang chọn; ngày bị trùng đông người vắng có chấm."""

    O = 34

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.tu = self.den = date.today()
        self.mau = M.LAM
        self.vang: dict[date, int] = {}
        self._dat_cao()

    def dat(self, tu: date, den: date, loai: str, vang: dict[date, int]) -> None:
        self.tu, self.den, self.mau, self.vang = tu, den, MAU_LOAI[loai], vang
        self._dat_cao()
        self.update()

    def _dau(self) -> date:
        d = self.tu.replace(day=1)
        # dải nghỉ vắt sang tháng sau: bắt đầu từ tuần có ngày đi để thấy trọn dải
        if (self.den.year, self.den.month) != (self.tu.year, self.tu.month):
            d = self.tu
        return d - timedelta(d.weekday())

    def _so_tuan(self) -> int:
        return max(5, min(7, (self.den - self._dau()).days // 7 + 1))

    def _dat_cao(self) -> None:
        self.setFixedHeight(52 + self._so_tuan() * self.O)

    def paintEvent(self, _e):  # noqa: N802
        p = _but(self)
        o = self.width() / 7
        p.setPen(M.q(M.CHU))
        p.setFont(phong(14, DAM))
        a, b = self.tu, self.den
        p.drawText(QRectF(2, 0, self.width(), 24), TRAI, f"Tháng {a.month}/{a.year}" if (a.year, a.month) == (b.year, b.month)
                   else f"Tháng {a.month}/{a.year} – {b.month}/{b.year}")
        p.setFont(phong(11.5, DAM))
        p.setPen(M.q(M.CHU_MO))
        for i in range(7):
            p.drawText(QRectF(i * o, 26, o, 20), GIUA, "CN" if i == 6 else f"T{i + 2}")
        dau = self._dau()
        for i in range(self._so_tuan() * 7):
            d = dau + timedelta(i)
            x, y = i % 7 * o, 48 + i // 7 * self.O
            trong = a <= d <= b
            if trong:
                p.setPen(Qt.PenStyle.NoPen)
                hai_dau = d in (a, b)
                p.setBrush(M.q(self.mau, 255 if hai_dau else 50))
                p.drawRoundedRect(QRectF(x + 2, y + 2, o - 4, self.O - 4), 9, 9)
                p.setPen(M.q(M.THE if hai_dau else M.CHU))
            else:
                p.setPen(M.q(M.CHU if d.month in (a.month, b.month) else M.CHU_MO))
            p.setFont(phong(13, DAM if trong else VUA))
            p.drawText(QRectF(x, y, o, self.O - (4 if self.vang.get(d) else 0)), GIUA, str(d.day))
            if self.vang.get(d):
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(M.q(M.THE if trong and d in (a, b) else M.HO_PHACH))
                for k in range(min(3, self.vang[d])):
                    p.drawEllipse(QPointF(x + o / 2 + (k - (min(3, self.vang[d]) - 1) / 2) * 6, y + self.O - 8), 1.8, 1.8)
        p.end()

