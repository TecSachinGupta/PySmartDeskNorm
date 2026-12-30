from PySide6.QtWidgets import QLabel, QPushButton

from views.components.PageHeader import PageHeader


def test_page_header_shows_title_subtitle_and_actions(qtbot):
    action = QPushButton("Add")
    header = PageHeader(title="Applications", subtitle="Tracked apps", actions=[action])
    qtbot.addWidget(header)

    assert header.findChild(QLabel, "pageHeaderTitle").text() == "Applications"
    assert header.findChild(QLabel, "pageHeaderSubtitle").text() == "Tracked apps"
    assert not header.findChild(QLabel, "pageHeaderSubtitle").isHidden()
    assert header.layout().itemAt(2).widget() is action
