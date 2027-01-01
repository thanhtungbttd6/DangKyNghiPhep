"""Đọc mã QR bằng camera của máy tính (OpenCV), chạy ở luồng riêng để màn hình không bị đứng."""

from __future__ import annotations

import sys
import time

from PySide6.QtCore import QThread, Signal
from PySide6.QtGui import QImage


def doc_ma(anh_xam, bo_doc=None) -> str:
    """Nội dung mã QR trong ảnh xám, rỗng nếu không có."""
    import cv2
    try:
        chu, *_ = (bo_doc or cv2.QRCodeDetector()).detectAndDecode(anh_xam)
    except (cv2.error, UnicodeDecodeError):     # ảnh mờ đôi khi làm bộ đọc báo lỗi: coi như chưa thấy mã
        return ""
    return chu.strip()


class MayQuet(QThread):
    hinh = Signal(QImage)
    ma = Signal(str)
    loi = Signal(str)

    def __init__(self, so_camera: int = 0, parent=None):
        super().__init__(parent)
        self.so_camera = so_camera
        self._chay = True

    def dung(self) -> None:
        self._chay = False
        self.wait(4000)

    def run(self) -> None:
        try:
            import cv2
        except ImportError:
            self.loi.emit("Chưa cài phần đọc camera. Vẫn dùng được súng quét hoặc gõ mã.")
            return
        cam = cv2.VideoCapture(self.so_camera, cv2.CAP_DSHOW if sys.platform == "win32" else cv2.CAP_ANY)
        if not cam.isOpened():
            self.loi.emit("Không mở được camera. Hãy kiểm tra máy có camera và không có phần mềm khác đang dùng.")
            cam.release()
            return
        bo_doc, vua_doc, luc, hong = cv2.QRCodeDetector(), "", 0.0, 0
        try:
            while self._chay:
                co, khung = cam.read()
                if not co:
                    hong += 1
                    if hong > 50:
                        self.loi.emit("Camera ngừng gửi hình. Hãy bật lại.")
                        return
                    self.msleep(40)
                    continue
                hong = 0
                chu = doc_ma(cv2.cvtColor(khung, cv2.COLOR_BGR2GRAY), bo_doc)
                if chu and (chu != vua_doc or time.monotonic() - luc > 4):
                    self.ma.emit(chu)
                if chu:
                    vua_doc, luc = chu, time.monotonic()
                rgb = cv2.cvtColor(khung, cv2.COLOR_BGR2RGB)
                cao, rong = rgb.shape[:2]
                self.hinh.emit(QImage(rgb.data, rong, cao, rong * 3, QImage.Format.Format_RGB888).copy())
                self.msleep(30)
        finally:
            cam.release()
