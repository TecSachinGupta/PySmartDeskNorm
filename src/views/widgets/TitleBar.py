from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QColor, QIcon
from PySide6.QtWidgets import QHBoxLayout, QLabel, QToolButton, QWidget

from utils.pixmap import tinted_icon_pixmap
from views.components.Button import Button
from views.components.Row import Row


class TitleBar(QWidget):
    HEIGHT = 48

    def __init__(self, *args, **kwargs):
        super().__init__()
        self.settings = kwargs.get("settings") or {}
        if kwargs.get("name") is not None:
            self.setObjectName(kwargs.get("name"))
        if kwargs.get("parent") is not None:
            self.setParent(kwargs.get("parent"))

        self.title_label = QLabel(self.settings.get("app_name", "App"))
        self.title_label.setObjectName("titleLabel")

        self.menu_button = self._panel_button("menuButton", "Menu", expanded=True)
        self.right_panel_button = self._panel_button("rightPanelButton", "right panel")
        self.apply_theme(self.settings.get("colors", {}))
        self._build_window_controls()
        self._build_layout()

    def _panel_button(self, name: str, label: str, *, expanded: bool = False) -> QToolButton:
        button = QToolButton()
        button.setObjectName(name)
        button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
        icon_size = self.settings.get("controls", {}).get("icon_size", 18)
        button.setIconSize(QSize(icon_size, icon_size))
        button.setFixedSize(28, 28)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        button.setCheckable(True)
        button.setChecked(expanded)

        def set_label(checked: bool) -> None:
            action = f"{'Hide' if checked else 'Show'} {label}"
            button.setToolTip(action)
            button.setAccessibleName(action)

        set_label(expanded)
        button.toggled.connect(set_label)
        return button

    def apply_theme(self, colors: dict) -> None:
        color = QColor(colors.get("textPrimaryColor", "#dce1ec"))
        for button, name in (
            (self.menu_button, "hamburger"),
            (self.right_panel_button, "panel-right"),
        ):
            button.setIcon(QIcon(tinted_icon_pixmap(name, button.iconSize(), color)))

    def _build_window_controls(self):
        colors = self.settings.get("colors", {})
        size = self.settings.get("controls", {}).get("window_control_size", 28)
        # A radius of half the side length is what makes the square button render circular.
        radius = size // 2

        self.minimize_button = Button(
            name="minimizeButton",
            label="\u2212",
            width=size,
            height=size,
            radius=radius,
            variant="secondary",
            themeColors=colors,
        )
        self.maximize_button = Button(
            name="maximizeButton",
            label="\u25a1",
            width=size,
            height=size,
            radius=radius,
            variant="secondary",
            themeColors=colors,
        )
        self.close_button = Button(
            name="closeButton",
            label="\u2715",
            width=size,
            height=size,
            radius=radius,
            variant="danger",
            themeColors=colors,
            backgroundColor=colors.get("errorColor", "#ff5555"),
        )

    def _build_layout(self):
        row = Row(
            name="titleBarRow",
            widgets=[
                self.menu_button,
                self.title_label,
                self.right_panel_button,
                self.minimize_button,
                self.maximize_button,
                self.close_button,
            ],
        )
        row_layout = row.layout()
        assert isinstance(row_layout, QHBoxLayout)
        margins = row_layout.contentsMargins()
        row_layout.setContentsMargins(margins.left(), 0, margins.right(), 0)
        row_layout.setStretch(1, 1)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(8)
        layout.addWidget(row)

        self.setFixedHeight(self.HEIGHT)

        self.minimize_button.clicked.connect(lambda: self.window().showMinimized())
        self.maximize_button.clicked.connect(self._toggle_maximize)
        self.close_button.clicked.connect(lambda: self.window().close())

    def _toggle_maximize(self):
        window = self.window()
        if window.isMaximized():
            window.showNormal()
        else:
            window.showMaximized()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            window_handle = self.window().windowHandle()
            if window_handle is not None:
                window_handle.startSystemMove()
        super().mousePressEvent(event)
