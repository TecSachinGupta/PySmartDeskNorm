from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon, QResizeEvent
from PySide6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLayout,
    QStackedWidget,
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
from services.application_service import ApplicationService
from services.navigation_service import NavigationService
from utils.resource import icon
from views.components.AnimatedToggle import AnimatedToggle
from views.components.AppCard import AppCard
from views.components.Button import Button
from views.components.EmptyState import EmptyState
from views.pages.About import About
from views.pages.Applications import Applications
from views.pages.Dashboard import Dashboard
from views.pages.Settings import Settings as SettingsPage
from views.pages.Tools import Tools
from views.widgets.CreditsBar import CreditsBar
from views.widgets.Sidebar import Sidebar
from views.widgets.TitleBar import TitleBar


class AppShell(QWidget):
    RIGHT_SIDEBAR_WIDTH = 168

    def __init__(
        self,
        name=None,
        parent=None,
        settings=None,
        settings_controller=None,
        application_service=None,
    ):
        super().__init__(parent)
        self.setObjectName(name or "appshell")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.settings = settings or {}
        self._settings_controller = settings_controller
        self.application_service = application_service or ApplicationService(self)

        self.title_bar = TitleBar(name="titleBar", parent=self, settings=self.settings)
        self.sidebar = Sidebar(name="sidebar", parent=self, settings=self.settings)
        self.right_sidebar = self._build_right_sidebar()
        self.logo_slot = self._build_logo_slot()
        self.stacked_widget = QStackedWidget(self)
        self.credits_bar = CreditsBar(
            copyright=self._copyright_text(),
            version=str(self.settings.get("version", "")),
            name="creditsBar",
            parent=self,
            settings=self.settings,
        )
        self.navigation_service = NavigationService(self)

        outer_layout = QVBoxLayout(self)
        # MainWindow owns the minimum width; a docked panel must not prevent narrowing.
        outer_layout.setHorizontalSizeConstraint(QLayout.SizeConstraint.SetNoConstraint)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)

        top_band = QHBoxLayout()
        top_band.setContentsMargins(0, 0, 0, 0)
        top_band.setSpacing(0)
        top_band.addWidget(self.logo_slot)
        top_band.addWidget(self.title_bar, 1)
        outer_layout.addLayout(top_band)

        self._content_column = QVBoxLayout()
        self._content_column.setContentsMargins(0, 0, 0, 0)
        self._content_column.setSpacing(0)
        self._content_column.addWidget(self.stacked_widget, 1)
        self._content_column.addWidget(self.credits_bar)

        body_layout = QGridLayout()
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)
        body_layout.addWidget(self.sidebar, 0, 0)
        body_layout.addLayout(self._content_column, 0, 1)
        body_layout.addWidget(self.right_sidebar, 0, 1, Qt.AlignmentFlag.AlignRight)
        body_layout.setColumnStretch(1, 1)
        outer_layout.addLayout(body_layout)

        self.title_bar.menu_button.toggled.connect(
            lambda expanded: self.sidebar.set_collapsed(not expanded)
        )
        self.sidebar.collapsed_changed.connect(self._sync_menu)
        self.title_bar.right_panel_button.toggled.connect(self._set_right_sidebar_visible)

        self._register_pages()
        self.navigation_service.page_changed.connect(self._show_page)
        self.navigation_service.page_changed.connect(self.sidebar.set_active_page)

        for item in self.sidebar.items:
            item.page_requested.connect(self.navigation_service.navigate)

        self.navigation_service.navigate(PAGE_ID_DASHBOARD)

    def _build_right_sidebar(self) -> QWidget:
        panel = QWidget(self)
        panel.setObjectName("rightSidebar")
        panel.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        panel.setFixedWidth(self.RIGHT_SIDEBAR_WIDTH)
        title = QLabel("Right Panel")
        title.setObjectName("sectionCardTitle")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.addWidget(title)
        layout.addStretch(1)
        layout.addWidget(EmptyState(title="Nothing here yet"))
        layout.addStretch(1)
        panel.hide()
        return panel

    def _sync_menu(self, collapsed: bool) -> None:
        self.title_bar.menu_button.setChecked(not collapsed)
        self.logo_slot.setFixedWidth(self.sidebar.width())
        self._layout_right_sidebar()

    def _set_right_sidebar_visible(self, visible: bool) -> None:
        self.right_sidebar.setVisible(visible)
        if visible:
            self.right_sidebar.raise_()
        self._layout_right_sidebar()

    def _layout_right_sidebar(self) -> None:
        panel_width = self.right_sidebar.width()
        content_width = self.width() - self.sidebar.width()
        minimum = self.stacked_widget.minimumSizeHint().width()
        # Overlay at narrow sizes so opening the panel can't squeeze the current page.
        docked = not self.right_sidebar.isHidden() and content_width - panel_width >= minimum
        self._content_column.setContentsMargins(0, 0, panel_width if docked else 0, 0)

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self._layout_right_sidebar()

    def _build_logo_slot(self) -> QLabel:
        slot = QLabel()
        slot.setObjectName("logoSlot")
        slot.setAttribute(Qt.WA_StyledBackground, True)
        slot.setFixedSize(Sidebar.WIDTH, TitleBar.HEIGHT)
        slot.setAlignment(Qt.AlignCenter)

        logo_path = icon("logo")
        if logo_path.is_file():
            size = self.settings.get("controls", {}).get("logo_size", 24)
            slot.setPixmap(QIcon(str(logo_path)).pixmap(QSize(size, size)))
        else:
            slot.setText(self.settings.get("app_name", "")[:1])
        return slot

    def _copyright_text(self) -> str:
        """Fall back to year + app name so the credits bar's left slot is never blank."""
        declared = self.settings.get("copyright", "")
        if declared:
            return declared
        year = self.settings.get("year", "")
        app_name = self.settings.get("app_name", "")
        return f"\u00a9 {year} {app_name}".strip()

    def _register_pages(self):
        settings_page = SettingsPage(
            name="settingsPage", settings=self.settings, controller=self._settings_controller
        )
        settings_page.credits_bar_visibility_changed.connect(self.credits_bar.setVisible)
        settings_page.credits_message_changed.connect(self.credits_bar.set_custom_message)
        self.credits_bar.setVisible(settings_page.controller.credits_bar_visible())
        self.credits_bar.set_custom_message(settings_page.controller.credits_message())

        dashboard = Dashboard(
            name="dashboardPage",
            settings=self.settings,
            application_service=self.application_service,
        )
        dashboard.add_application_requested.connect(self._start_add_application)
        dashboard.tools_requested.connect(lambda: self.navigation_service.navigate(PAGE_ID_TOOLS))
        pages = [
            (PAGE_ID_DASHBOARD, dashboard),
            (
                PAGE_ID_APPLICATIONS,
                Applications(
                    name="applicationsPage",
                    settings=self.settings,
                    application_service=self.application_service,
                ),
            ),
            (PAGE_ID_TOOLS, Tools(name="toolsPage", settings=self.settings)),
            (PAGE_ID_SETTINGS, settings_page),
            (PAGE_ID_ABOUT, About(name="aboutPage", settings=self.settings)),
        ]
        for page_id, widget in pages:
            self.stacked_widget.addWidget(widget)
            self.navigation_service.register_page(page_id, widget)

    def apply_theme(self, settings: dict) -> None:
        self.settings = settings
        colors = settings.get("colors", {})
        for widget in self.findChildren(QWidget):
            if hasattr(widget, "settings"):
                widget.settings = settings
            if isinstance(widget, (Button, AnimatedToggle, AppCard, Sidebar, TitleBar)):
                widget.apply_theme(colors)
        self._layout_right_sidebar()

    def _start_add_application(self):
        self.navigation_service.navigate(PAGE_ID_APPLICATIONS)
        self.navigation_service.widget_for(PAGE_ID_APPLICATIONS).start_add_flow()

    def _show_page(self, page_id: str):
        widget = self.navigation_service.widget_for(page_id)
        if widget is not None:
            self.stacked_widget.setCurrentWidget(widget)
