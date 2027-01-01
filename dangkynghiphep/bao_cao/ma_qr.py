"""Vẽ mã QR bằng nét vuông (không qua file ảnh) nên in ra luôn sắc nét."""

from __future__ import annotations

from functools import lru_cache

import segno
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPixmap


@lru_cache(maxsize=256)
def _o_den(noi_dung: str) -> tuple[tuple[int, ...], ...]:
    return tuple(tuple(h) for h in segno.make(noi_dung, error="m", micro=False).matrix)


def ve(p: QPainter, o: QRectF, noi_dung: str, mau: str = "#000000") -> None:
    """Vẽ vào ô ``o``, tự chừa viền trắng để máy quét nhận được."""
    den = _o_den(noi_dung)
    canh = o.width() / (len(den) + 4)
    p.save()
    p.fillRect(o, Qt.GlobalColor.white)
    p.setRenderHint(QPainter.RenderHint.Antialiasing, False)
    for y, hang in enumerate(den):
        for x, co in enumerate(hang):
            if co:
                # nới nhẹ để hai ô liền nhau không hở khe khi in
                p.fillRect(QRectF(o.x() + (x + 2) * canh, o.y() + (y + 2) * canh, canh * 1.03, canh * 1.03), QColor(mau))
    p.restore()


def anh(noi_dung: str, co: int = 220) -> QPixmap:
    pm = QPixmap(co * 2, co * 2)
    pm.fill(Qt.GlobalColor.white)
    p = QPainter(pm)
    ve(p, QRectF(0, 0, co * 2, co * 2), noi_dung)
    p.end()
    pm.setDevicePixelRatio(2)
    return pm
