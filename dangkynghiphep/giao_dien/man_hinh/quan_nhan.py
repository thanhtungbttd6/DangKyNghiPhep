"""Màn Quân nhân: danh sách sĩ quan, QNCN; thêm, sửa, nhập từ Excel, in thẻ QR."""

from __future__ import annotations

from datetime import date

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QHBoxLayout, QPlainTextEdit, QVBoxLayout, QWidget, QFileDialog

from dangkynghiphep.bao_cao import giay_in, ma_qr
from dangkynghiphep.du_lieu import excel
from dangkynghiphep.giao_dien import bieu_tuong
from dangkynghiphep.giao_dien.chu_de import M, phong
from dangkynghiphep.giao_dien.do_hoa import ThanhPhep
from dangkynghiphep.giao_dien.don_nghi import DongDon, hoi_noi_luu, mo_file
from dangkynghiphep.giao_dien.hieu_ung import thong_bao
from dangkynghiphep.giao_dien.hop_thoai import HopThoai, bao_loi, hoi_xac_nhan
from dangkynghiphep.giao_dien.man_hinh.co_so import ManHinh, don_sach, hang, nhan, o_chon, o_chu, truong
from dangkynghiphep.giao_dien.thanh_phan import NutBieuTuong, The, TrangThaiTrong, nut, o_bang, tao_bang
from dangkynghiphep.nghiep_vu import danh_muc, phep, thong_ke
from dangkynghiphep.nghiep_vu.thoi_gian import khoang, so_nam

DAM = QFont.Weight.DemiBold


class SuaQuanNhan(HopThoai):
    def __init__(self, cha, kho, q: dict | None = None):
        super().__init__(cha, "Sửa thông tin" if q else "Thêm quân nhân", "user-round" if q else "user-plus", rong=620)
        self.kho, self.q = kho, q
        g = q or {}
        self.ho_ten = o_chu("Nguyễn Văn An", g.get("ho_ten", ""))
        self.loai = o_chon([(v, k) for k, v in danh_muc.LOAI_QUAN_NHAN.items()])
        self.loai.setCurrentIndex(max(0, self.loai.findData(g.get("loai"))))
        self.cap_bac = o_chon(danh_muc.CAP_BAC, sua_duoc=True)
        self.cap_bac.setCurrentText(g.get("cap_bac", "Trung uý"))
        self.chuc_vu = o_chon(danh_muc.CHUC_VU_GOI_Y, sua_duoc=True)
        self.chuc_vu.setCurrentText(g.get("chuc_vu", ""))
        self.don_vi = o_chon([(v["ten"], v["id"]) for v in kho.cac_don_vi()])
        self.don_vi.setCurrentIndex(max(0, self.don_vi.findData(g.get("don_vi_id"))))
        self.nam_sinh = o_chu("1995", str(g.get("nam_sinh") or ""))
        nn = g.get("nhap_ngu", "")
        self.nhap_ngu = o_chu("09/2015", f"{nn[5:]}/{nn[:4]}" if nn else "")
        self.que = o_chu("Xã, tỉnh", g.get("que_quan", ""))
        self.sdt = o_chu("Số điện thoại", g.get("so_dien_thoai", ""))
        self.cong = o_chon([(v, k) for k, v in danh_muc.CONG_THEM.items()])
        self.cong.setCurrentIndex(max(0, self.cong.findData(g.get("cong_them", 0))))
        self.than.addLayout(hang(truong("Họ và tên", self.ho_ten), truong("Đơn vị", self.don_vi)))
        self.than.addLayout(hang(truong("Cấp bậc", self.cap_bac), truong("Chức vụ", self.chuc_vu), truong("Đối tượng", self.loai)))
        self.than.addLayout(hang(truong("Năm sinh", self.nam_sinh, "Cần khi đăng ký bằng điện thoại"),
                                 truong("Nhập ngũ", self.nhap_ngu, "Để tính số ngày phép năm"),
                                 truong("Phép cộng thêm", self.cong, "Khi đơn vị ở xa nhà")))
        self.than.addLayout(hang(truong("Quê quán", self.que), truong("Điện thoại", self.sdt)))
        self.loi = nhan("", 13, mau=M.DO, xuong_dong=True)
        self.than.addWidget(self.loi)
        self.them_nut(nut("Thôi", "nhe")).clicked.connect(self.reject)
        b = self.them_nut(nut("Lưu", "chinh", "check"))
        b.clicked.connect(self.luu)
        b.setDefault(True)
        self.ho_ten.setFocus()

    def luu(self) -> None:
        try:
            if self.nam_sinh.text().strip() and not self.nam_sinh.text().strip().isdigit():
                raise ValueError("Năm sinh chưa đúng.")
            self.id = self.kho.luu_quan_nhan({
                "ho_ten": self.ho_ten.text(), "loai": self.loai.currentData(), "cap_bac": self.cap_bac.currentText(),
                "chuc_vu": self.chuc_vu.currentText(), "don_vi_id": self.don_vi.currentData(), "nam_sinh": self.nam_sinh.text().strip(),
                "nhap_ngu": self.nhap_ngu.text(), "que_quan": self.que.text(), "so_dien_thoai": self.sdt.text(),
                "cong_them": self.cong.currentData()}, self.q and self.q["id"])
            self.accept()
        except ValueError as loi:
            self.loi.setText(str(loi))


class ManHinhQuanNhan(ManHinh):
    TIEU_DE = "Quân nhân"
    MO_TA = "Danh sách sĩ quan, quân nhân chuyên nghiệp và số ngày phép từng đồng chí."

    def __init__(self, kho):
        super().__init__(kho, rong_ben=330)
        self.chon_id: int | None = None
        for chu, kieu, ten, viec in (("Nhập từ Excel", "", "file-spreadsheet", self.nhap_excel), ("Thêm", "chinh", "user-plus", self.them)):
            self.tieu_de.them_nut(nut(chu, kieu, ten)).clicked.connect(viec)
        h = QHBoxLayout()
        h.setSpacing(10)
        self.tim = o_chu("Tìm theo tên, mã, chức vụ")
        self.tim.addAction(bieu_tuong.icon("search", M.CHU_MO, 18), self.tim.ActionPosition.LeadingPosition)
        self.tim.textChanged.connect(self._ve)
        h.addWidget(self.tim, 1)
        self.don_vi = o_chon([("Mọi đơn vị", None)])
        self.don_vi.setMinimumWidth(180)
        self.don_vi.currentIndexChanged.connect(self._ve)
        h.addWidget(self.don_vi)
        b = nut("In thẻ QR", "phu", "qr-code")
        b.setToolTip("In thẻ cho mọi đồng chí đang hiện trong danh sách")
        b.clicked.connect(lambda: self.in_the(self.ds))
        h.addWidget(b)
        self.than.addLayout(h)
        self.bang = tao_bang(["Họ và tên", "Cấp bậc", "Chức vụ", "Đơn vị", "Còn phép"], 0)
        for cot, rong in ((1, 104), (2, 216), (3, 168), (4, 88)):
            self.bang.setColumnWidth(cot, rong)
        self.bang.setMinimumHeight(420)
        self.bang.itemSelectionChanged.connect(self._chon)
        self.bang.cellDoubleClicked.connect(lambda *_: self.sua())
        self.than.addWidget(self.bang, 1)
        t = The()
        self.ho_so = QVBoxLayout()
        self.ho_so.setSpacing(10)
        t.noi_dung.addLayout(self.ho_so)
        self.ben.addWidget(t)
        self.ben.addStretch(1)
        self.ds: list[dict] = []

    def resizeEvent(self, e) -> None:
        super().resizeEvent(e)
        hep = self.width() < 1100
        self.bang.setColumnWidth(1, 98 if hep else 104)
        self.bang.setColumnWidth(2, 196 if hep else 216)
        self.bang.setColumnHidden(3, hep)       # cửa sổ hẹp: đơn vị đã có ở ô lọc và hồ sơ bên phải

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

    def _ve(self, *_a) -> None:
        self.ds = self.kho.cac_quan_nhan(self.don_vi.currentData(), self.tim.text())
        nam, don, cd = date.today().year, self.kho.cac_don(danh_muc.CON_HIEU_LUC), self.kho.cai_dat
        self.bang.blockSignals(True)
        self.bang.setRowCount(len(self.ds))
        dong = -1
        for i, q in enumerate(self.ds):
            tc = phep.tieu_chuan(q["nhap_ngu"], q["cong_them"], nam, cd)
            con = tc - thong_ke.da_dung(q["id"], nam, don, cd, True)
            for k, o in enumerate((o_bang(q["ho_ten"], True), o_bang(q["cap_bac"]), o_bang(q["chuc_vu"]), o_bang(q["don_vi"]),
                                   o_bang(f"{con} / {tc}"))):
                self.bang.setItem(i, k, o)
            if q["id"] == self.chon_id:
                dong = i
        self.bang.clearSelection()
        if self.ds:
            self.bang.selectRow(max(0, dong))
        self.bang.blockSignals(False)
        self._chon()

    def _chon(self) -> None:
        r = self.bang.currentRow() if self.bang.selectedItems() else -1
        don_sach(self.ho_so)
        if not 0 <= r < len(self.ds):
            self.chon_id = None
            co = bool(self.kho.cac_don_vi())
            trong = TrangThaiTrong("users", "Chưa có ai" if not self.tim.text() else "Không tìm thấy",
                                   ("Bấm Thêm để nhập từng đồng chí, hoặc Nhập từ Excel để đưa cả danh sách vào." if co else
                                    "Trước hết hãy tạo các đơn vị ở màn Cài đặt.") if not self.tim.text() else "Thử gõ ít chữ hơn.")
            self.ho_so.addWidget(trong)
            return
        q = self.ds[r]
        self.chon_id = q["id"]
        h = QHBoxLayout()
        c = QVBoxLayout()
        c.setSpacing(2)
        c.addWidget(nhan(q["ho_ten"], 18, QFont.Weight.Bold, xuong_dong=True))
        c.addWidget(nhan(f"{danh_muc.LOAI_QUAN_NHAN[q['loai']]}, {q['cap_bac']}", 13, mau=M.CHU_PHU))
        c.addWidget(nhan(q["chuc_vu"], 13, mau=M.CHU_PHU, xuong_dong=True))
        c.addStretch(1)
        h.addLayout(c, 1)
        qr = nhan()
        qr.setPixmap(ma_qr.anh(q["ma"], 92))
        qr.setToolTip(f"Mã {q['ma']}")
        h.addWidget(qr, 0, Qt.AlignmentFlag.AlignTop)
        self.ho_so.addLayout(h)
        p = self.kho.phep_nam(q, date.today().year)
        self.ho_so.addWidget(nhan(f"Còn {p['con']} ngày phép năm {p['nam']}", 15, DAM))
        t = ThanhPhep()
        t.dat(p)
        self.ho_so.addWidget(t)
        self.ho_so.addWidget(nhan(f"Cả năm {p['tieu_chuan']}, đã nghỉ {p['da_dung']}"
                                  + (f", đang chờ {p['dang_cho']}" if p["dang_cho"] else ""), 12.5, mau=M.CHU_PHU))
        for ten, v in (("Mã", q["ma"]), ("Đơn vị", q["don_vi"]), ("Năm sinh", q["nam_sinh"]),
                       ("Nhập ngũ", f"{q['nhap_ngu'][5:]}/{q['nhap_ngu'][:4]}, {so_nam(q['nhap_ngu'], date.today())} năm" if q["nhap_ngu"] else ""),
                       ("Quê quán", q["que_quan"]), ("Điện thoại", q["so_dien_thoai"])):
            h = QHBoxLayout()
            a = nhan(ten, 13, mau=M.CHU_PHU)
            a.setFixedWidth(86)
            h.addWidget(a, 0, Qt.AlignmentFlag.AlignTop)
            h.addWidget(nhan(str(v or "Chưa ghi"), 13.5, xuong_dong=True), 1)
            self.ho_so.addLayout(h)
        b = nut("Đăng ký nghỉ", "chinh", "calendar-plus")
        b.clicked.connect(lambda: self.di_toi.emit("dang_ky", (q["id"], "may")))
        self.ho_so.addWidget(b)
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(6)
        for chu, ten, viec in (("Sửa", "pencil", self.sua), ("Thẻ QR", "id-card", lambda: self.in_the([q]))):
            b = nut(chu, "", ten)
            b.clicked.connect(viec)
            h.addWidget(b, 1)
        b = NutBieuTuong("trash-2", "Chuyển đơn vị khác, xuất ngũ", True, 36)
        b.clicked.connect(lambda: self._chuyen(q))
        h.addWidget(b)
        self.ho_so.addWidget(w)
        cu = self.kho.cac_don(quan_nhan_id=q["id"])[:4]
        if cu:
            self.ho_so.addWidget(nhan("Lần nghỉ gần đây", 13.5, DAM))
        for d in cu:
            w = DongDon(d, self.kho, khoang(d["tu_ngay"], d["den_ngay"]), co_chip=False, chinh=danh_muc.LOAI_NGHI[d["loai"]])
            w.bam.connect(lambda i: self.di_toi.emit("don", i))
            self.ho_so.addWidget(w)

    def _can_don_vi(self) -> bool:
        if self.kho.cac_don_vi():
            return True
        bao_loi(self, "Chưa có đơn vị", "Hãy vào màn Cài đặt, mục Đơn vị để tạo đơn vị trước.")
        return False

    def them(self) -> None:
        if self._can_don_vi():
            self._mo_sua(SuaQuanNhan(self, self.kho), "Đã thêm quân nhân")

    def sua(self) -> None:
        if self.chon_id:
            self._mo_sua(SuaQuanNhan(self, self.kho, self.kho.quan_nhan(self.chon_id)), "Đã lưu thay đổi")

    def _mo_sua(self, hop: SuaQuanNhan, xong: str) -> None:
        if hop.exec():
            self.chon_id = hop.id
            self.lam_moi()
            self.da_doi.emit()
            thong_bao(self, "thanh_cong", xong)

    def _chuyen(self, q: dict) -> None:
        if not hoi_xac_nhan(self, f"Đưa {q['ho_ten']} khỏi danh sách?",
                            "Dùng khi đồng chí chuyển đơn vị khác hoặc xuất ngũ. Lịch sử nghỉ vẫn được giữ.", "Đưa khỏi danh sách", True):
            return
        try:
            self.kho.cho_chuyen(q["id"])
        except ValueError as loi:
            bao_loi(self, "Chưa làm được", str(loi))
            return
        self.lam_moi()
        self.da_doi.emit()

    def in_the(self, ds: list[dict]) -> None:
        if not ds:
            return
        dich = hoi_noi_luu(self, "Lưu thẻ QR", f"The-QR-{ds[0]['ma'] if len(ds) == 1 else f'{len(ds)}-dong-chi'}.pdf", "PDF (*.pdf)")
        if dich:
            try:
                mo_file(giay_in.xuat_the(dich, ds, self.kho.cai_dat))
                thong_bao(self, "thanh_cong", f"Đã tạo {len(ds)} thẻ QR", "In ra giấy A4, cắt theo viền và ép nhựa để dùng lâu.")
            except ValueError as loi:
                bao_loi(self, "Chưa lưu được", str(loi))

    def nhap_excel(self) -> None:
        if not self._can_don_vi():
            return
        hop = HopThoai(self, "Nhập danh sách từ Excel", "file-spreadsheet", "ngoc", rong=560)
        hop.than.addWidget(nhan("1. Lấy file mẫu, điền mỗi đồng chí một dòng.\n2. Chọn file đã điền. Phần mềm kiểm tra trước, chưa ghi "
                                "ngay.", 14, xuong_dong=True))
        ket = QPlainTextEdit()
        ket.setReadOnly(True)
        ket.setFont(phong(13))
        ket.setMinimumHeight(170)
        ket.hide()
        hop.than.addWidget(ket)
        mau, chon = hop.them_nut(nut("Lấy file mẫu", "", "download")), hop.them_nut(nut("Chọn file", "phu", "folder-open"))
        ghi = hop.them_nut(nut("Ghi vào sổ", "chinh", "check"))
        ghi.setEnabled(False)
        doc: list[dict] = []

        def lay_mau():
            dich = hoi_noi_luu(hop, "Lưu file mẫu", "Mau-danh-sach-quan-nhan.xlsx", "Excel (*.xlsx)")
            if dich:
                try:
                    excel.tao_bieu_mau(dich, [v["ten"] for v in self.kho.cac_don_vi()])
                    mo_file(dich)
                except OSError:
                    bao_loi(hop, "Chưa lưu được", "File này có đang mở trong Excel không?")

        def chon_file():
            ten, _ = QFileDialog.getOpenFileName(hop, "Chọn file danh sách", "", "Excel (*.xlsx *.xlsm)")
            if not ten:
                return
            try:
                tot, loi = excel.doc_danh_sach(ten, self.kho.cac_don_vi(), self.kho.cac_quan_nhan(ca_da_chuyen=True))
            except (ValueError, OSError) as e:
                bao_loi(hop, "Chưa đọc được file", str(e))
                return
            doc[:] = tot
            ket.setPlainText("\n".join([f"Nhập được {len(tot)} đồng chí."] + [f"  {q['ho_ten']}, {q['don_vi']}" for q in tot]
                                       + ([f"\nBỏ qua {len(loi)} dòng:"] + [f"  {x}" for x in loi] if loi else [])))
            ket.show()
            ghi.setEnabled(bool(tot))

        def ghi_so():
            try:
                so = self.kho.luu_nhieu_quan_nhan(doc)
            except ValueError as e:
                bao_loi(hop, "Chưa ghi được", str(e))
                return
            hop.accept()
            self.lam_moi()
            self.da_doi.emit()
            thong_bao(self, "thanh_cong", f"Đã thêm {so} đồng chí")
        mau.clicked.connect(lay_mau)
        chon.clicked.connect(chon_file)
        ghi.clicked.connect(ghi_so)
        hop.exec()
