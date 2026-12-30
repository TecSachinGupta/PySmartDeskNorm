from PySide6.QtCore import QEvent, QSettings

from configs.Settings import Settings
from configs.Themes import Themes
from constants import PAGE_ID_SETTINGS
from controllers.settings_controller import SettingsController
from services.settings_service import SettingsService
from views.components.Button import Button
from views.containers.AppShell import AppShell
from views.containers.MainWindow import MainWindow
from views.widgets.Sidebar import Sidebar, SidebarItem
from views.widgets.TitleBar import TitleBar


# NOTE: an integration test that also asserts on TitleBar, Sidebar and AppShell;
# kept whole to preserve the original assertions.
def test_main_window_hosts_app_shell_chrome(qtbot):
    settings = Settings().items

    title_bar = TitleBar(name="titlebar", parent=None, settings=settings)
    sidebar = Sidebar(name="sidebar", parent=None, settings=settings)
    shell = AppShell(name="appshell", settings=settings)
    window = MainWindow()

    qtbot.addWidget(title_bar)
    qtbot.addWidget(sidebar)
    qtbot.addWidget(shell)
    qtbot.addWidget(window)

    assert title_bar.title_label.text() == settings["app_name"]
    assert isinstance(sidebar, Sidebar)
    assert isinstance(shell, AppShell)
    assert isinstance(window.centralWidget(), AppShell)
    assert shell.stacked_widget is not None
    assert isinstance(sidebar.items[0], SidebarItem)


def test_settings_theme_switch_refreshes_existing_custom_widgets(qtbot, tmp_path):
    window = MainWindow()
    qtbot.addWidget(window)
    window._on_theme_changed("default", Themes(theme="default"))

    shell = window.centralWidget()
    button = Button(
        parent=shell,
        label="Theme test",
        tooltipLabel="Theme test tooltip",
        variant="primary",
        themeColors=window.settings["colors"],
    )
    qtbot.addWidget(button)
    button.enterEvent(QEvent(QEvent.Enter))
    tooltip = button._tooltip
    settings_page = shell.navigation_service.widget_for(PAGE_ID_SETTINGS)

    controller = SettingsController(
        settings_service=SettingsService(
            settings=QSettings(str(tmp_path / "settings.ini"), QSettings.IniFormat)
        ),
        on_theme_change=window._on_theme_changed,
    )
    window.settings_controller = controller
    settings_page.controller = controller
    settings_page.theme_combo.setCurrentText("Default")

    def painted_background():
        return button.grab().toImage().pixelColor(button.width() // 2, 4).name()

    assert painted_background() == Themes(theme="default").items["colors"]["accentColor"].lower()
    settings_page.theme_combo.setCurrentText("Dracula")

    colors = Themes(theme="dracula").items["colors"]
    assert window.theme_name == "dracula"
    assert window.theme.items["theme_name"] == "Dracula"
    assert painted_background() == colors["primaryColor"].lower()
    assert button._backgroundHoverColor == colors["accentColor"]
    assert settings_page.credits_bar_toggle._handle_checked_brush.color().name() == (
        colors["accentColor"].lower()
    )
    assert colors["accentColor"] in tooltip.styleSheet()
    assert colors["textActiveColor"] in tooltip.styleSheet()

    controls = (shell.title_bar.menu_button, shell.title_bar.right_panel_button)
    dark_icons = [button.icon().pixmap(button.iconSize()).toImage() for button in controls]
    settings_page.theme_combo.setCurrentText("Bright")
    for button, dark_icon in zip(controls, dark_icons, strict=True):
        light_icon = button.icon().pixmap(button.iconSize()).toImage()
        assert not light_icon.isNull()
        assert light_icon != dark_icon
