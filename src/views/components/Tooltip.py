from PySide6.QtGui import QColor
from PySide6.QtWidgets import QGraphicsDropShadowEffect, QLabel


class Tooltip(QLabel):
    style = """
                QLabel {{		
                    background-color: {backgroundColor};	
                    color: {textColor};
                    padding-left: 10px;
                    padding-right: 10px;
                    border-radius: 17px;
                    border: 0px solid transparent;
                    font: 800 9pt "Segoe UI";
                }}
            """

    def __init__(
        self,
        name=None,
        parent=None,
        backgroundColor=None,
        textColor=None,
        tooltipText=None,
        themeColors=None,
        **kwargs,
    ):
        super().__init__(parent)
        if name is not None:
            self.setObjectName(name)
        else:
            self.setObjectName("label_tooltip")

        self._background_color_override = backgroundColor
        self._text_color_override = textColor
        self.apply_theme(themeColors or {})
        self.setMinimumHeight(34)
        self.setText(tooltipText or "")
        self.adjustSize()

        # SET DROP SHADOW
        self.shadow = QGraphicsDropShadowEffect(self)
        self.shadow.setBlurRadius(30)
        self.shadow.setXOffset(0)
        self.shadow.setYOffset(0)
        self.shadow.setColor(QColor(0, 0, 0, 80))
        self.setGraphicsEffect(self.shadow)

    def apply_theme(self, colors, *, backgroundColor=None, textColor=None):
        if backgroundColor is not None:
            self._background_color_override = backgroundColor
        if textColor is not None:
            self._text_color_override = textColor
        background_color = (
            backgroundColor
            or self._background_color_override
            or colors.get("surfaceColor")
            or "#343b48"
        )
        text_color = (
            textColor or self._text_color_override or colors.get("textPrimaryColor") or "#f5f6f9"
        )
        self.setStyleSheet(
            self.style.format(backgroundColor=background_color, textColor=text_color)
        )
