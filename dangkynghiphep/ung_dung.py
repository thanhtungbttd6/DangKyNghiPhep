"""Khởi động phần mềm."""

from __future__ import annotations

import argparse
import sys

from PySide6.QtCore import QLibraryInfo, QLocale, Qt, QTranslator
from PySide6.QtWidgets import QApplication

from dangkynghiphep.cau_hinh import TEN_DAY_DU, ghi_so_dang_dung, so_dang_dung


def tao_app(argv: list[str] | None = None) -> QApplication:
    from dangkynghiphep.giao_dien import bieu_tuong
    from dangkynghiphep.giao_dien.chu_de import QSS, M, nap_phong_chu, phong

    app = QApplication.instance() or QApplication(argv or sys.argv)
    app.setApplicationName(TEN_DAY_DU)
    app.setStyle("Fusion")
    QLocale.setDefault(QLocale(QLocale.Language.Vietnamese))
    dich = QTranslator(app)         # hộp thoại sẵn có của Qt (in, chọn file) hiện tiếng Việt nếu có bản dịch
    if dich.load("qtbase_vi", QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)):
        app.installTranslator(dich)
    nap_phong_chu()
    app.setFont(phong(14))
    app.setStyleSheet(QSS)
    app.setWindowIcon(bieu_tuong.icon("luggage", M.LAM, 64))
    return app


class PhienLamViec:
    """Sổ đang mở và cửa sổ của nó. Chuyển sổ thì mở cửa sổ mới rồi bỏ cửa sổ cũ, nên không màn nào giữ số liệu sổ trước."""

    def __init__(self, loai: str, moi: bool = False):
        self._mo(loai, moi)
        self.cua_so.showMaximized()

    def _mo(self, loai: str, moi: bool) -> None:
        from dangkynghiphep.du_lieu.so_mau import mo_so
        from dangkynghiphep.giao_dien.cua_so_chinh import CuaSoChinh
        self.kho = mo_so(loai, moi)
        self.cua_so = CuaSoChinh(self.kho)
        self.cua_so.doi_so.connect(self.doi, Qt.ConnectionType.QueuedConnection)
        ghi_so_dang_dung(loai)

    def doi(self, loai: str, moi: bool = False) -> None:
        from dangkynghiphep.giao_dien.hieu_ung import thong_bao
        from dangkynghiphep.giao_dien.man_hinh.co_so import quen_pin
        kho_cu, cu = self.kho, self.cua_so
        cu.dong_viec_nen()
        quen_pin()
        kho_cu.dong()               # phải đóng file trước: Windows không cho xoá file đang mở
        self._mo(loai, moi)
        if cu.isMaximized():
            self.cua_so.showMaximized()
        else:
            self.cua_so.setGeometry(cu.geometry())
            self.cua_so.show()
        cu.hide()
        cu.deleteLater()
        if loai == "mau":
            thong_bao(self.cua_so, "thong_tin", "Đang xem dữ liệu mẫu", "Tên và số đều là giả. Dữ liệu thật vẫn giữ nguyên.")
        else:
            thong_bao(self.cua_so, "thong_tin", "Đang dùng dữ liệu thật", "Bắt đầu từ màn Cài đặt: ghi tên đơn vị, thêm các đơn vị trực thuộc."
                      if not self.kho.cac_don_vi() else self.kho.cai_dat.ten_don_vi)


def chay(argv: list[str] | None = None) -> int:
    ts = argparse.ArgumentParser(prog="python -m dangkynghiphep", description=TEN_DAY_DU)
    ts.add_argument("--du-lieu-mau", action="store_true", help="mở dữ liệu mẫu (tên giả)")
    ts.add_argument("--du-lieu-mau-moi", action="store_true", help="tạo lại dữ liệu mẫu từ đầu rồi mở")
    ts.add_argument("--du-lieu-that", action="store_true", help="mở dữ liệu thật của đơn vị")
    t, con_lai = ts.parse_known_args(argv)
    app = tao_app([sys.argv[0], *con_lai])
    loai = "that" if t.du_lieu_that else "mau" if t.du_lieu_mau or t.du_lieu_mau_moi else so_dang_dung()
    phien = PhienLamViec(loai, t.du_lieu_mau_moi)
    ma = app.exec()
    phien.cua_so.dong_viec_nen()
    phien.kho.dong()
    return ma
