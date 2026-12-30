from PySide6.QtCore import QPointF, QRectF, QSize
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap

from utils.resource import icon


def tinted_icon_pixmap(name: str, size: QSize, color: QColor) -> QPixmap:
    return tint_pixmap(QIcon(str(icon(name))).pixmap(size), color)


def tint_pixmap(pixmap: QPixmap, color: QColor) -> QPixmap:
    if pixmap.isNull():
        return pixmap
    tinted = QPixmap(pixmap)
    with QPainter(tinted) as painter:
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
        painter.fillRect(QRectF(QPointF(), tinted.deviceIndependentSize()), color)
    return tinted
