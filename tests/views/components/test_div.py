from PySide6.QtWidgets import QLabel, QVBoxLayout

from views.components.Div import Div


def test_div_wraps_layout_and_applies_optional_properties(qtbot):
    content = QVBoxLayout()
    content.addWidget(QLabel("Content"))
    div = Div(content, name="contentDiv", color="#123456")
    qtbot.addWidget(div)

    assert div.objectName() == "contentDiv"
    assert div.layout() is content
    assert "background: #123456" in div.styleSheet()
