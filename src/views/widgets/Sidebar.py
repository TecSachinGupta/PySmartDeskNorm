from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QSizePolicy, QToolButton, QVBoxLayout, QWidget

from constants import (
    PAGE_ID_ABOUT,
    PAGE_ID_APPLICATIONS,
    PAGE_ID_DASHBOARD,
    PAGE_ID_SETTINGS,
    PAGE_ID_TOOLS,
)
from views.components.Column import Column


class SidebarItem(QWidget):
    clicked = Signal(str)

    def __init__(
        self,
        page_id: str,
        label: str,
        icon_text: str = "•",
        active: bool = False,
        badge: str | None = None,
        parent=None,
    ):
        super().__init__(parent)
        self.page_id = page_id
        self.active = active
        self.icon_label = QLabel(icon_text)
        self.label = QLabel(label)
        self.badge_label = QLabel(badge) if badge else None
        self._build_ui()

    def _build_ui(self):
        self.setObjectName("sidebarItem")
        # Plain QWidget subclasses ignore QSS backgrounds without this.
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(38)
        self.setToolTip(self.label.text())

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

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.page_id)
        super().mousePressEvent(event)


class Sidebar(QWidget):
    collapsed_changed = Signal(bool)
    dock_changed = Signal(bool)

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
        self.docked_right = False
        self.items = [
            SidebarItem(PAGE_ID_DASHBOARD, "Dashboard", icon_text="⌂", active=True),
            SidebarItem(PAGE_ID_APPLICATIONS, "Apps", icon_text="▣"),
            SidebarItem(PAGE_ID_TOOLS, "Tools", icon_text="⌕"),
            SidebarItem(PAGE_ID_SETTINGS, "Settings", icon_text="⚙"),
            SidebarItem(PAGE_ID_ABOUT, "About", icon_text="i"),
        ]
        self._build_ui()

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

        self.toggle_button = QToolButton()
        self.dock_button = QToolButton()
        self.toggle_button.clicked.connect(self._toggle_collapsed)
        self.dock_button.clicked.connect(self._toggle_dock)
        for button in (self.toggle_button, self.dock_button):
            button.setFixedSize(36, 30)
            button.setCursor(Qt.CursorShape.PointingHandCursor)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(9, 12, 9, 12)
        layout.setSpacing(8)
        self._controls = QHBoxLayout()
        self._controls.setSpacing(4)
        self._controls.addWidget(self.toggle_button)
        self._controls.addWidget(self.dock_button)
        layout.addLayout(self._controls)
        layout.addWidget(top_group)
        # Flexible spacer keeps the bottom group flush to the sidebar's bottom edge.
        layout.addStretch(1)
        layout.addWidget(bottom_group)
        self._update_controls()

    def _toggle_collapsed(self) -> None:
        self.collapsed = not self.collapsed
        for item in self.items:
            item.set_collapsed(self.collapsed)
        self.setFixedWidth(self.COLLAPSED_WIDTH if self.collapsed else self.WIDTH)
        self._update_controls()
        self.collapsed_changed.emit(self.collapsed)

    def _toggle_dock(self) -> None:
        self.docked_right = not self.docked_right
        self._update_controls()
        self.dock_changed.emit(self.docked_right)

    def _update_controls(self) -> None:
        if self.collapsed:
            direction = QHBoxLayout.Direction.TopToBottom
        elif self.docked_right:
            direction = QHBoxLayout.Direction.RightToLeft
        else:
            direction = QHBoxLayout.Direction.LeftToRight
        self._controls.setDirection(direction)
        points_right = self.collapsed != self.docked_right
        self.toggle_button.setArrowType(
            Qt.ArrowType.RightArrow if points_right else Qt.ArrowType.LeftArrow
        )
        self.dock_button.setText("\u21e4" if self.docked_right else "\u21e5")
        for button, label in (
            (self.toggle_button, "Expand sidebar" if self.collapsed else "Collapse sidebar"),
            (self.dock_button, "Move sidebar left" if self.docked_right else "Move sidebar right"),
        ):
            button.setAccessibleName(label)
            button.setToolTip(label)

    def set_active_page(self, page_id: str) -> None:
        for item in self.items:
            item.active = item.page_id == page_id
            item._apply_state()
