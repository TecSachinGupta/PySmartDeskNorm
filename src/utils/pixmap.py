from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QColor, QPainter, QPixmap


def tint_pixmap(pixmap: QPixmap, color: QColor) -> QPixmap:
    if pixmap.isNull():
        return pixmap
    tinted = QPixmap(pixmap)
    with QPainter(tinted) as painter:
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
        painter.fillRect(QRectF(QPointF(), tinted.deviceIndependentSize()), color)
    return tinted
