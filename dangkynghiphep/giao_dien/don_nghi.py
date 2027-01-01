"""Thành phần hiển thị đơn nghỉ dùng ở nhiều màn: dòng đơn, danh sách nhận xét, hộp thoại chi tiết, duyệt, in giấy."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QRectF, Qt, QUrl, Signal
from PySide6.QtGui import QDesktopServices, QFont, QPageSize, QPainter
from PySide6.QtWidgets import QFileDialog, QFrame, QHBoxLayout, QScrollArea, QSizePolicy, QVBoxLayout, QWidget

from dangkynghiphep.bao_cao import giay_in
from dangkynghiphep.cau_hinh import thu_muc_con
from dangkynghiphep.du_lieu.kho import Kho
from dangkynghiphep.giao_dien.chu_de import M
from dangkynghiphep.giao_dien.do_hoa import ThanhBuoc
from dangkynghiphep.giao_dien.hieu_ung import thong_bao
from dangkynghiphep.giao_dien.hop_thoai import HopThoai, bao_loi, hoi_xac_nhan
from dangkynghiphep.giao_dien.man_hinh.co_so import chip_hinh, chu_cai, don_sach, hang, nhan, o_chu, qua_pin, truong
from dangkynghiphep.giao_dien.thanh_phan import Chip, nut
from dangkynghiphep.nghiep_vu import danh_muc, phep
from dangkynghiphep.nghiep_vu.kiem_tra import CHAN, NHAC, NhanXet
from dangkynghiphep.nghiep_vu.thoi_gian import khoang, viet_luc, viet_thu

DAM = QFont.Weight.DemiBold
TONG_LOAI = {"phep": "lam", "dac_biet": "lam", "tranh_thu": "ngoc"}


def chip_trang_thai(d: dict, kho: Kho) -> Chip:
    if phep.qua_han(d, datetime.now()):
        return Chip("Quá hạn chưa về", "do")
    return Chip(danh_muc.ten_trang_thai(d["trang_thai"], kho.cai_dat.cap), danh_muc.TRANG_THAI[d["trang_thai"]][1])


def danh_sach_nhan_xet(bo_cuc: QVBoxLayout, ds: list[NhanXet]) -> None:
    """Đổ các nhận xét vào layout: đỏ không được, vàng cần để ý, xanh ổn."""
    don_sach(bo_cuc)
    for n in ds:
        ten, tong = {CHAN: ("circle-x", "do"), NHAC: ("triangle-alert", "ho_phach")}.get(n.muc, ("circle-check", "xanh"))
        h = QHBoxLayout()
        h.setSpacing(10)
        h.addWidget(chip_hinh(ten, tong, 28), 0, Qt.AlignmentFlag.AlignTop)
        c = nhan(n.chu, 13.5, xuong_dong=True)
        c.setMinimumHeight(28)
        c.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
        h.addWidget(c, 1)
        bo_cuc.addLayout(h)


class DongDon(QFrame):
    """Một dòng đơn: chữ cái tên, họ tên, tóm tắt, trạng thái. Bấm để mở chi tiết."""

    bam = Signal(int)

    def __init__(self, d: dict, kho: Kho, phu: str = "", nut_phai: QWidget | None = None, co_chip: bool = True, chinh: str = ""):
        super().__init__()
        self.d = d
        self.setObjectName("dongDon")
        self.setStyleSheet(f"QFrame#dongDon {{ border: none; border-radius: 11px; background: transparent; }}"
                           f"QFrame#dongDon:hover {{ background: {M.LAM_NHAT_2}; }}")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        h = QHBoxLayout(self)
        h.setContentsMargins(8, 8, 8, 8)
        h.setSpacing(12)
        h.addWidget(chu_cai(d["ho_ten"], 40, TONG_LOAI[d["loai"]]))
        cot = QVBoxLayout()
        cot.setSpacing(1)
        cot.addWidget(nhan(chinh or d["ho_ten"], 14, DAM))
        cot.addWidget(nhan(phu or f"{d['don_vi']}. {danh_muc.LOAI_NGHI[d['loai']]} {khoang(d['tu_ngay'], d['den_ngay'])}", 12.5,
                           mau=M.CHU_PHU))
        for i in range(cot.count()):            # cột hẹp thì cắt chữ, không đẩy vỡ khung
            cot.itemAt(i).widget().setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        h.addLayout(cot, 1)
        if co_chip:
            h.addWidget(chip_trang_thai(d, kho))
        if nut_phai:
            h.addWidget(nut_phai)

    def mouseReleaseEvent(self, e):  # noqa: N802
        if e.button() == Qt.MouseButton.LeftButton and self.rect().contains(e.position().toPoint()):
            self.bam.emit(self.d["id"])


def cac_buoc_don(d: dict, kho: Kho) -> list[tuple[str, str]]:
    """Dữ liệu cho ``ThanhBuoc``: Đăng ký → các cấp duyệt → Nghỉ → Đã về."""
    cd = kho.cai_dat
    duyet = [b for b in phep.cac_buoc(d["loai"], bool(d["la_dai_doi"]), cd) if b != "da_duyet"]
    ten = {"cho_don_vi": "Đại đội", "cho_chi_huy": "Đại đội" if cd.cap == "dai_doi" else "Tiểu đoàn", "cho_cap_tren": "Cấp trên"}
    thu_tu = [*danh_muc.CHO_DUYET, "da_duyet", "dang_nghi", "da_ve"]
    tt = d["trang_thai"]
    dung = tt not in thu_tu
    if dung:        # không duyệt / huỷ: dừng ở bước đang chờ lúc đó
        tt = next((v["tu_trang_thai"] for v in reversed(kho.dien_bien(d["id"])) if v["hanh_dong"] in ("khong_duyet", "huy")), duyet[0])
    vi_tri = thu_tu.index(tt)
    kq = [("Đăng ký", "xong")]
    for b in duyet:
        i = thu_tu.index(b)
        kq.append((ten[b], "xong" if i < vi_tri else ("loi" if dung else "dang") if i == vi_tri else "chua"))
    if dung:
        return kq
    return kq + [("Rời đơn vị", "xong" if vi_tri >= 4 else "dang" if vi_tri == 3 else "chua"),
                 ("Đã về", "xong" if vi_tri == 5 else "dang" if vi_tri == 4 else "chua")]


# ---------- việc làm với đơn ----------
def dong_y(cha: QWidget, kho: Kho, d: dict) -> bool:
    if not qua_pin(cha, kho):
        return False
    try:
        sau = kho.dong_y(d["id"], nguoi_duyet(d, kho))
    except ValueError as loi:
        bao_loi(cha, "Chưa duyệt được", str(loi))
        return False
    if sau == "da_duyet":
        thong_bao(cha, "thanh_cong", f"Đã duyệt cho {d['ho_ten']}", "Có thể in giấy nghỉ ngay.")
    else:
        thong_bao(cha, "thanh_cong", "Đã đồng ý", f"Đơn của {d['ho_ten']} chuyển sang: "
                                                  f"{danh_muc.ten_trang_thai(sau, kho.cai_dat.cap).lower()}.")
    return True


def nguoi_duyet(d: dict, kho: Kho) -> str:
    return {"cho_don_vi": f"Chỉ huy {d['don_vi']}", "cho_chi_huy": f"Chỉ huy {kho.cai_dat.ten_don_vi}",
            "cho_cap_tren": kho.cai_dat.cap_tren or "Cấp trên"}.get(d["trang_thai"], "")


def khong_duyet(cha: QWidget, kho: Kho, d: dict) -> bool:
    if not qua_pin(cha, kho):
        return False
    hop = HopThoai(cha, "Không duyệt đơn này", "circle-x", "do", rong=540)
    hop.than.addWidget(nhan(f"{d['ho_ten']}, {danh_muc.LOAI_NGHI[d['loai']].lower()} {khoang(d['tu_ngay'], d['den_ngay'])}.",
                            mau=M.CHU_PHU, xuong_dong=True))
    o = o_chu("Ví dụ: Đơn vị đang diễn tập")
    hop.than.addWidget(truong("Lý do", o))
    hop.than.addLayout(_goi_y(o, ["Trùng nhiệm vụ", "Quá đông người vắng", "Lùi sang đợt sau"]))
    hop.them_nut(nut("Thôi", "nhe")).clicked.connect(hop.reject)
    b = hop.them_nut(nut("Không duyệt", "nguy_hiem"))

    def gui():
        try:
            kho.khong_duyet(d["id"], o.text(), nguoi_duyet(d, kho))
            hop.accept()
        except ValueError as loi:
            o.setPlaceholderText(str(loi))
            o.setProperty("loi", "true")
            o.style().polish(o)
            o.setFocus()
    b.clicked.connect(gui)
    b.setDefault(True)
    o.setFocus()
    return bool(hop.exec())


def _goi_y(o, ds: list[str]) -> QHBoxLayout:
    h = QHBoxLayout()
    h.setSpacing(6)
    for chu in ds:
        b = nut(chu, "the_loc")
        b.setAutoDefault(False)
        b.clicked.connect(lambda _=False, c=chu: o.setText(c))
        h.addWidget(b)
    h.addStretch(1)
    return h


def ghi_di_ve(cha: QWidget, kho: Kho, d: dict) -> bool:
    """Đã duyệt → rời đơn vị; đang nghỉ → đã về."""
    try:
        if d["trang_thai"] == "da_duyet":
            kho.ghi_di(d["id"])
            thong_bao(cha, "thanh_cong", f"{d['ho_ten']} đã rời đơn vị", f"Hẹn về {d['gio_ve']} {viet_thu(d['den_ngay'])}.")
        else:
            muon = phep.qua_han(d, datetime.now())
            kho.ghi_ve(d["id"])
            thong_bao(cha, "canh_bao" if muon else "thanh_cong", f"{d['ho_ten']} đã về đơn vị",
                      f"Về muộn so với giấy nghỉ ({d['gio_ve']} {viet_thu(d['den_ngay'])})." if muon else "Về đúng thời gian.")
        return True
    except ValueError as loi:
        bao_loi(cha, "Chưa ghi được", str(loi))
        return False


class _XemGiay(QWidget):
    """Hình giấy nghỉ đúng như khi in."""

    def __init__(self, d: dict, kho: Kho):
        super().__init__()
        self.d, self.kho = d, kho
        self.setFixedSize(735, 518)

    def paintEvent(self, _e):  # noqa: N802
        p = QPainter(self)
        p.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
        p.fillRect(self.rect(), Qt.GlobalColor.white)
        p.setPen(M.q(M.VIEN_DAM))
        p.drawRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5))
        p.scale(self.width() / giay_in.GIAY_RONG, self.width() / giay_in.GIAY_RONG)
        giay_in.ve_giay_nghi(p, self.d, self.kho.cai_dat, datetime.now().date())
        p.end()


def mo_file(duong_dan: Path) -> None:
    QDesktopServices.openUrl(QUrl.fromLocalFile(str(duong_dan)))


def hoi_noi_luu(cha: QWidget, tieu_de: str, ten: str, loai: str) -> Path | None:
    chon, _ = QFileDialog.getSaveFileName(cha, tieu_de, str(thu_muc_con("giay-to") / ten), loai)
    return Path(chon) if chon else None


def in_giay(cha: QWidget, kho: Kho, d: dict) -> None:
    hop = HopThoai(cha, "Giấy nghỉ", "printer", rong=790)
    hop.than.addWidget(_XemGiay(d, kho), 0, Qt.AlignmentFlag.AlignHCenter)
    hop.than.addWidget(nhan("Trực ban quét mã QR trên giấy khi đồng chí đi và về, phần mềm tự ghi giờ.", 13, mau=M.CHU_PHU))
    hop.them_nut(nut("Đóng", "nhe")).clicked.connect(hop.reject)
    luu = hop.them_nut(nut("Lưu PDF", ten_bieu_tuong="file-down"))
    b_in = hop.them_nut(nut("In giấy", "chinh", "printer"))

    def luu_pdf():
        dich = hoi_noi_luu(hop, "Lưu giấy nghỉ", f"Giay-nghi-{d['ma']}.pdf", "PDF (*.pdf)")
        if dich:
            try:
                mo_file(giay_in.xuat_giay_nghi(dich, d, kho.cai_dat))
                hop.accept()
            except ValueError as loi:
                bao_loi(hop, "Chưa lưu được", str(loi))

    def in_ra():
        from PySide6.QtPrintSupport import QPrintDialog, QPrinter
        may = QPrinter(QPrinter.PrinterMode.HighResolution)
        giay_in.dat_trang(may, QPageSize.PageSizeId.A5, True)
        may.setFullPage(True)
        if QPrintDialog(may, hop).exec():
            try:
                giay_in.in_giay_nghi(may, d, kho.cai_dat)
                hop.accept()
            except ValueError as loi:
                bao_loi(hop, "Chưa in được", str(loi))
    luu.clicked.connect(luu_pdf)
    b_in.clicked.connect(in_ra)
    hop.exec()


class ChiTietDon(HopThoai):
    """Mọi thông tin và mọi việc có thể làm với một đơn. ``da_doi``: đơn vừa thay đổi."""

    da_doi = Signal()

    def __init__(self, cha: QWidget, kho: Kho, don_id: int):
        d = kho.don(don_id)
        super().__init__(cha, f"{danh_muc.LOAI_NGHI[d['loai']]} {d['ma']}", "file-text", TONG_LOAI[d["loai"]], rong=640)
        self.kho, self.don_id = kho, don_id
        cuon = QScrollArea()
        cuon.setWidgetResizable(True)
        cuon.setFrameShape(QFrame.Shape.NoFrame)
        cuon.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        trong = QWidget()
        cuon.setWidget(trong)
        self.cot = QVBoxLayout(trong)
        self.cot.setContentsMargins(0, 0, 8, 0)
        self.cot.setSpacing(14)
        cuon.setMinimumHeight(min(500, max(360, cha.window().height() - 260)))
        self.than.addWidget(cuon)
        self._ve()

    def _ve(self) -> None:
        don_sach(self.cot)
        while self.chan.count() > 1:
            w = self.chan.takeAt(1).widget()
            w.hide()
            w.deleteLater()
        kho, d = self.kho, self.kho.don(self.don_id)
        h = QHBoxLayout()
        h.setSpacing(12)
        h.addWidget(chu_cai(d["ho_ten"], 52, TONG_LOAI[d["loai"]]))
        c = QVBoxLayout()
        c.setSpacing(1)
        c.addWidget(nhan(d["ho_ten"], 18, QFont.Weight.Bold))
        c.addWidget(nhan(f"{d['cap_bac']}, {d['chuc_vu']}, {d['don_vi']}", 13.5, mau=M.CHU_PHU))
        h.addLayout(c, 1)
        h.addWidget(chip_trang_thai(d, kho))
        self.cot.addLayout(h)
        buoc = ThanhBuoc()
        buoc.dat(cac_buoc_don(d, kho))
        self.cot.addWidget(buoc)

        so = f"{d['so_ngay']} ngày" + (f", thêm {d['ngay_duong']} ngày đi đường" if d["ngay_duong"] else "")
        thuc = phep.so_ngay_thuc(d, kho.cai_dat)
        if thuc != d["so_ngay"]:
            so = f"{thuc} ngày (về sớm, đã duyệt {d['so_ngay']} ngày)"
        o = lambda t, v: self._o(t, v or "Chưa ghi")  # noqa: E731
        self.cot.addLayout(hang(o("Đi", f"{d['gio_di']}, {viet_thu(d['tu_ngay'])}"), o("Về", f"{d['gio_ve']}, {viet_thu(d['den_ngay'])}")))
        self.cot.addLayout(hang(o("Số ngày", so), o("Nơi nghỉ", d["noi_nghi"])))
        self.cot.addLayout(hang(o("Lý do", d["ly_do"]), o("Liên hệ", ", ".join(filter(None, (d["so_dien_thoai"], d["phuong_tien"]))))))
        if d["trang_thai"] in danh_muc.CHO_DUYET:
            nx = QVBoxLayout()
            nx.setSpacing(8)
            danh_sach_nhan_xet(nx, kho.xem_truoc(d))
            self.cot.addLayout(nx)
        self.cot.addWidget(nhan("Diễn biến", 14, DAM))
        for v in kho.dien_bien(d["id"]):
            h = QHBoxLayout()
            h.setSpacing(12)
            g = nhan(viet_luc(v["luc"]), 12.5, mau=M.CHU_PHU)
            g.setFixedWidth(126)
            h.addWidget(g, 0, Qt.AlignmentFlag.AlignTop)
            chu = danh_muc.HANH_DONG[v["hanh_dong"]]
            if v["hanh_dong"] == "dang_ky":
                chu += f" ({danh_muc.CACH_DANG_KY[d['cach_dang_ky']].lower()})"
            h.addWidget(nhan(". ".join(filter(None, (chu, v["nguoi"], v["y_kien"]))), 13, xuong_dong=True), 1)
            self.cot.addLayout(h)
        self.cot.addStretch(1)
        self._nut(d)

    @staticmethod
    def _o(ten: str, gia_tri: str) -> QWidget:
        w = QFrame()
        w.setObjectName("oTin")
        w.setStyleSheet(f"QFrame#oTin {{ background: {M.NEN_PHU}; border: none; border-radius: 10px; }}")
        c = QVBoxLayout(w)
        c.setContentsMargins(12, 8, 12, 9)
        c.setSpacing(1)
        c.addWidget(nhan(ten, 12, mau=M.CHU_PHU))
        c.addWidget(nhan(gia_tri, 14, DAM, xuong_dong=True))
        return w

    def _nut(self, d: dict) -> None:
        kho, tt = self.kho, d["trang_thai"]

        def them(chu, kieu, ten, viec):
            b = self.them_nut(nut(chu, kieu, ten))
            b.setAutoDefault(False)
            b.clicked.connect(lambda: self._lam(viec))
        viec_truoc = kho.viec_truoc(d["id"])
        if viec_truoc:
            them("Bấm nhầm, quay lại", "nhe", "undo-2", lambda: self._quay_lai(viec_truoc))
        if tt in (*danh_muc.CHO_DUYET, "da_duyet"):
            them("Huỷ đơn", "nhe", "ban", lambda: self._huy(d))
        if tt in danh_muc.CHO_DUYET:
            tren = tt == "cho_cap_tren"
            them("Cấp trên không duyệt" if tren else "Không duyệt", "", "x", lambda: khong_duyet(self, kho, d))
            them("Cấp trên đồng ý" if tren else "Đồng ý", "chinh", "check", lambda: dong_y(self, kho, d))
        if tt in danh_muc.DUOC_NGHI:
            them("In giấy nghỉ", "", "printer", lambda: in_giay(self, kho, d))
        if tt == "da_duyet":
            them("Ghi rời đơn vị", "chinh", "log-out", lambda: ghi_di_ve(self, kho, d))
        elif tt == "dang_nghi":
            them("Ghi đã về", "chinh", "log-in", lambda: ghi_di_ve(self, kho, d))

    def _lam(self, viec) -> None:
        if viec():
            self.da_doi.emit()
            self._ve()

    def _huy(self, d: dict) -> bool:
        if not hoi_xac_nhan(self, "Huỷ đơn này?", f"Đơn của {d['ho_ten']} sẽ không còn hiệu lực. Số ngày phép được trả lại.",
                            "Huỷ đơn", True):
            return False
        if d["trang_thai"] == "da_duyet" and not qua_pin(self, self.kho):
            return False
        return self._thu(lambda: self.kho.huy(d["id"]), "Đã huỷ đơn")

    def _quay_lai(self, viec: dict) -> bool:
        ten = danh_muc.HANH_DONG[viec["hanh_dong"]]
        if not hoi_xac_nhan(self, "Quay lại bước trước?", f"Việc “{ten}” lúc {viet_luc(viec['luc'])} sẽ được bỏ đi.", "Quay lại"):
            return False
        if viec["hanh_dong"] in ("dong_y", "khong_duyet", "huy") and not qua_pin(self, self.kho):
            return False
        return self._thu(lambda: self.kho.quay_lai(self.don_id), "Đã quay lại bước trước")

    def _thu(self, viec, xong: str) -> bool:
        try:
            viec()
        except ValueError as loi:
            bao_loi(self, "Chưa làm được", str(loi))
            return False
        thong_bao(self, "thong_tin", xong)
        return True

