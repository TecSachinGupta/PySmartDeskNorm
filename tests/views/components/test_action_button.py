from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel

from views.components.ActionButton import ActionButton


def test_action_button_shows_content_and_emits_click(qtbot):
    button = ActionButton(title="Create", description="Start a new project")
    qtbot.addWidget(button)
    received = []
    button.clicked.connect(lambda: received.append(True))

    qtbot.mouseClick(button, Qt.LeftButton)

    assert button.findChild(QLabel, "actionButtonTitle").text() == "Create"
    assert button.findChild(QLabel, "actionButtonDescription").text() == "Start a new project"
    assert received == [True]
