"""Thông báo ở góc màn hình Windows khi có người hết hạn nghỉ. Hiện cả khi phần mềm đang thu nhỏ, mỗi việc nhắc một lần."""

from __future__ import annotations

from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import QSystemTrayIcon, QWidget

from dangkynghiphep.cau_hinh import TEN_PHAN_MEM
from dangkynghiphep.giao_dien import am_thanh, bieu_tuong
from dangkynghiphep.giao_dien.chu_de import M
from dangkynghiphep.nghiep_vu.canh_bao import NHOM, CanhBao, tom_tat

NHAC_LIEN = ("qua_han", "sap_ve")       # phát sinh trong lúc đang mở thì nhắc ngay


class NhacViec(QObject):
    bam = Signal()                      # người dùng bấm vào thông báo hoặc biểu tượng cạnh đồng hồ

    def __init__(self, cua_so: QWidget):
        super().__init__(cua_so)
        self.da_nhac: set[str] | None = None
        self.khay = QSystemTrayIcon(bieu_tuong.icon("luggage", M.LAM, 64), self)
        self.khay.setToolTip(TEN_PHAN_MEM)
        self.khay.messageClicked.connect(self.bam)
        self.khay.activated.connect(lambda _ly_do: self.bam.emit())
        if QSystemTrayIcon.isSystemTrayAvailable():
            self.khay.show()

    def xem(self, ds: list[CanhBao], bat: bool = True) -> str:
        """Gọi khi mở phần mềm và mỗi phút. Trả nội dung vừa thông báo, rỗng nếu không có gì mới."""
        lan_dau = self.da_nhac is None
        moi = [c for c in ds if c.loai in NHAC_LIEN and (lan_dau or c.khoa not in self.da_nhac)]
        self.da_nhac = (self.da_nhac or set()) | {c.khoa for c in ds}
        if lan_dau:
            tieu_de, chu = "Hôm nay cần chú ý", tom_tat(ds)
        elif len(moi) == 1:
            tieu_de, chu = NHOM[moi[0].loai][0], f"{moi[0].ten}, {moi[0].chu}"
        else:
            tieu_de, chu = "Có việc mới cần chú ý", tom_tat(moi)
        if not chu or not bat:
            return ""
        if self.khay.isVisible():
            self.khay.showMessage(tieu_de, chu, QSystemTrayIcon.MessageIcon.Warning, 12_000)
        am_thanh.phat("canh_bao")
        return chu

    def dong(self) -> None:
        self.khay.hide()
