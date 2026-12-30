from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMainWindow

from configs import Settings, Themes
from controllers.settings_controller import SettingsController
from services.settings_service import SettingsService
from views.components.Tooltip import Tooltip
from views.containers.AppShell import AppShell


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._base_settings = Settings().items
        self.theme_name = SettingsService().get_theme(
            default=self._base_settings.get("theme", "default")
        )
        self.theme = Themes(theme=self.theme_name)
        self.settings = {**self._base_settings, **self.theme.items}
        self.settings_controller = SettingsController(on_theme_change=self._on_theme_changed)
        self.setWindowTitle(self.settings.get("app_name", "App"))
        if self.settings.get("custom_title_bar", False):
            self.setWindowFlags(self.windowFlags() | Qt.FramelessWindowHint)
        self.setMinimumSize(
            self.settings.get("size", {}).get("minimum", {}).get("width", 800),
            self.settings.get("size", {}).get("minimum", {}).get("height", 600),
        )
        self.resize(
            self.settings.get("size", {}).get("preferred", {}).get("width", 1024),
            self.settings.get("size", {}).get("preferred", {}).get("height", 768),
        )
        self.render()

    def render(self):
        shell = AppShell(settings=self.settings, settings_controller=self.settings_controller)
        self.setCentralWidget(shell)

    def _on_theme_changed(self, theme_name: str, theme: Themes) -> None:
        self.theme_name = theme_name
        self.theme = theme
        self.settings = {**self._base_settings, **theme.items}

        shell = self.centralWidget()
        if isinstance(shell, AppShell):
            shell.apply_theme(self.settings)
        colors = self.settings.get("colors", {})
        for tooltip in self.findChildren(Tooltip):
            tooltip.apply_theme(colors)
