from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from configs.Themes import Themes
from utils.resource import resource_path
from views.containers.AppShell import AppShell
from views.widgets.Sidebar import Sidebar
from views.widgets.TitleBar import TitleBar


def test_theme_tokens_are_present_and_apply_sets_stylesheet():
    themes = Themes()

    assert "spacing" in themes.items
    assert "typography" in themes.items
    assert "radius" in themes.items

    app = QApplication.instance() or QApplication([])
    themes.apply(app)

    stylesheet = app.styleSheet()
    assert isinstance(stylesheet, str)
    assert stylesheet != ""
    assert "border-radius" in stylesheet.lower() or "font-family" in stylesheet.lower()


def test_theme_files_share_the_same_nested_schema():
    theme_paths = sorted(resource_path("themes").glob("*.json"))
    themes = [Themes(theme=path.stem).items for path in theme_paths]

    def schema(value):
        if isinstance(value, dict):
            return {key: schema(nested) for key, nested in value.items()}
        if isinstance(value, list):
            return [schema(item) for item in value]
        return type(value)

    assert len(themes) == 3
    assert all(schema(theme) == schema(themes[0]) for theme in themes[1:])


def test_bright_theme_uses_readable_text_on_its_light_and_accent_surfaces():
    colors = Themes(theme="bright").items["colors"]

    def luminance(color):
        channels = [int(color[index : index + 2], 16) / 255 for index in (1, 3, 5)]
        linear = [
            channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
            for channel in channels
        ]
        return sum(
            weight * channel
            for weight, channel in zip((0.2126, 0.7152, 0.0722), linear, strict=True)
        )

    def contrast(foreground, background):
        brighter, darker = sorted((luminance(foreground), luminance(background)), reverse=True)
        return (brighter + 0.05) / (darker + 0.05)

    light_surfaces = (
        colors["backgroundColor"],
        colors["primaryBackgroundColor"],
        colors["secondaryBackgroundColor"],
        colors["surfaceColor"],
    )
    for text_color in ("textPrimaryColor", "textSecondaryColor"):
        assert all(contrast(colors[text_color], surface) >= 4.5 for surface in light_surfaces)
    assert all(
        contrast(colors["textActiveColor"], colors[accent]) >= 4.5
        for accent in ("primaryColor", "accentColor")
    )


def test_swapping_theme_changes_appearance_without_code_changes():
    """A different theme file must restyle the app with no code change."""
    app = QApplication.instance() or QApplication([])

    default_qss = Themes(theme="default").apply(app)
    dracula_qss = Themes(theme="dracula").apply(app)
    bright_qss = Themes(theme="bright").apply(app)

    assert default_qss != dracula_qss != bright_qss
    assert app.styleSheet() == bright_qss

    # Each theme's own palette must actually reach the stylesheet.
    assert Themes(theme="dracula").items["colors"]["accentColor"] in dracula_qss
    assert Themes(theme="bright").items["colors"]["primaryBackgroundColor"] in bright_qss


def test_chrome_widgets_carry_no_inline_stylesheet(qtbot):
    """Chrome must pull from the applied theme rather than styling itself."""
    settings = Themes().items | {"app_name": "PySmartDeskNorm"}

    title_bar = TitleBar(name="titleBar", settings=settings)
    sidebar = Sidebar(name="sidebar", settings=settings)
    shell = AppShell(settings=settings)
    for widget in (title_bar, sidebar, shell):
        qtbot.addWidget(widget)

    assert shell.styleSheet() == ""
    assert shell.objectName() == "appshell"
    assert sidebar.styleSheet() == ""
    assert title_bar.title_label.styleSheet() == ""
    assert all(item.styleSheet() == "" for item in sidebar.items)


def test_themed_widgets_opt_into_styled_backgrounds(qtbot):
    """Plain QWidget subclasses silently ignore QSS backgrounds without this attribute."""
    shell = AppShell(settings={})
    qtbot.addWidget(shell)

    assert shell.testAttribute(Qt.WA_StyledBackground)
    assert shell.sidebar.testAttribute(Qt.WA_StyledBackground)
    assert shell.credits_bar.testAttribute(Qt.WA_StyledBackground)
    assert all(item.testAttribute(Qt.WA_StyledBackground) for item in shell.sidebar.items)
