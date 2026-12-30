from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel

from views.components.ToolCard import ToolCard


def test_tool_card_displays_metadata_and_emits_tool_id(qtbot):
    card = ToolCard(
        tool_id="format",
        title="Formatter",
        category="Development",
        description="Format source files",
    )
    qtbot.addWidget(card)
    received = []
    card.clicked.connect(received.append)

    qtbot.mouseClick(card, Qt.LeftButton)

    assert card.findChild(QLabel, "toolCardTitle").text() == "Formatter"
    assert card.findChild(QLabel, "toolCardCategory").text() == "Development"
    assert card.findChild(QLabel, "toolCardDescription").text() == "Format source files"
    assert received == ["format"]
