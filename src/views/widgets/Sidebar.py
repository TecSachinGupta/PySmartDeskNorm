from __future__ import annotations

from itertools import pairwise

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from constants import (
    PAGE_ID_ABOUT,
    PAGE_ID_APPLICATIONS,
    PAGE_ID_DASHBOARD,
    PAGE_ID_SETTINGS,
    PAGE_ID_TOOLS,
)
from utils.pixmap import tinted_icon_pixmap
from views.components.Column import Column


class SidebarItem(QPushButton):
    page_requested = Signal(str)

    def __init__(
        self,
        page_id: str,
        label: str,
        icon_name: str,
        active: bool = False,
        badge: str | None = None,
        parent=None,
    ):
        super().__init__(parent)
        self.page_id = page_id
        self.icon_name = icon_name
        self.active = active
        self.icon_label = QLabel()
        self.label = QLabel(label)
        self.badge_label = QLabel(badge) if badge else None
        self._build_ui()
        self.clicked.connect(lambda: self.page_requested.emit(self.page_id))

    def _build_ui(self):
        self.setObjectName("sidebarItem")
        # Plain QWidget subclasses ignore QSS backgrounds without this.
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(38)
        self.setToolTip(self.label.text())
        self.setAccessibleName(self.label.text())
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        for label in (self.icon_label, self.label, self.badge_label):
            if label is not None:
                label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        self.icon_label.setObjectName("sidebarItemIcon")
        self.icon_label.setAlignment(Qt.AlignCenter)
        self.icon_label.setFixedWidth(22)
        self.label.setObjectName("sidebarItemLabel")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)
        layout.addWidget(self.icon_label)
        layout.addWidget(self.label, 1)

        if self.badge_label is not None:
            self.badge_label.setObjectName("sidebarItemBadge")
            self.badge_label.setAlignment(Qt.AlignCenter)
            layout.addWidget(self.badge_label)

        self._apply_state()

    def set_collapsed(self, collapsed: bool) -> None:
        self.label.setVisible(not collapsed)
        if self.badge_label is not None:
            self.badge_label.setVisible(not collapsed)

    def _apply_state(self):
        # Styling comes from the applied theme's QSS via this dynamic property.
        self.setProperty("active", self.active)
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()


class Sidebar(QWidget):
    collapsed_changed = Signal(bool)

    WIDTH = 136
    COLLAPSED_WIDTH = 56
    TOP_PAGE_IDS = (PAGE_ID_DASHBOARD, PAGE_ID_APPLICATIONS, PAGE_ID_TOOLS)
    BOTTOM_PAGE_IDS = (PAGE_ID_SETTINGS, PAGE_ID_ABOUT)

    def __init__(self, name=None, parent=None, settings=None):
        super().__init__(parent)
        if name is not None:
            self.setObjectName(name)
        self.settings = settings or {}
        self.collapsed = False
        self.items = [
            SidebarItem(PAGE_ID_DASHBOARD, "Dashboard", "home", active=True),
            SidebarItem(PAGE_ID_APPLICATIONS, "Apps", "component"),
            SidebarItem(PAGE_ID_TOOLS, "Tools", "drawing-compass"),
            SidebarItem(PAGE_ID_SETTINGS, "Settings", "filter"),
            SidebarItem(PAGE_ID_ABOUT, "About", "info"),
        ]
        self._build_ui()
        self.apply_theme(self.settings.get("colors", {}))

    def _build_ui(self):
        self.setObjectName("sidebar")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setFixedWidth(self.WIDTH)

        self.top_items = [i for i in self.items if i.page_id in self.TOP_PAGE_IDS]
        self.bottom_items = [i for i in self.items if i.page_id in self.BOTTOM_PAGE_IDS]

        top_group = Column(name="sidebarTopGroup", widgets=self.top_items)
        top_group.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Maximum)
        bottom_group = Column(name="sidebarBottomGroup", widgets=self.bottom_items)
        bottom_group.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Maximum)
        for group in (top_group, bottom_group):
            group_layout = group.layout()
            assert group_layout is not None
            group_layout.setContentsMargins(0, 0, 0, 0)
            group_layout.setSpacing(4)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(9, 12, 9, 12)
        layout.setSpacing(8)
        layout.addWidget(top_group)
        # Flexible spacer keeps the bottom group flush to the sidebar's bottom edge.
        layout.addStretch(1)
        divider = QWidget()
        divider.setObjectName("sidebarDivider")
        divider.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        divider.setFixedHeight(1)
        layout.addWidget(divider)
        layout.addWidget(bottom_group)
        for first, second in pairwise(self.items):
            QWidget.setTabOrder(first, second)

    def set_collapsed(self, collapsed: bool) -> None:
        if self.collapsed == collapsed:
            return
        self.collapsed = collapsed
        for item in self.items:
            item.set_collapsed(collapsed)
        self.setFixedWidth(self.COLLAPSED_WIDTH if collapsed else self.WIDTH)
        self.collapsed_changed.emit(collapsed)

    def apply_theme(self, colors: dict) -> None:
        color = QColor(colors.get("textPrimaryColor", "#dce1ec"))
        for item in self.items:
            item.icon_label.setPixmap(tinted_icon_pixmap(item.icon_name, QSize(16, 16), color))

    def set_active_page(self, page_id: str) -> None:
        for item in self.items:
            item.active = item.page_id == page_id
            item._apply_state()
