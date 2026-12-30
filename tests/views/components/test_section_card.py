from PySide6.QtWidgets import QLabel

from views.components.SectionCard import SectionCard


def test_section_card_contains_title_and_child_widgets(qtbot):
    content = QLabel("Setting")
    card = SectionCard(title="Appearance", content_widgets=[content])
    qtbot.addWidget(card)

    assert card.findChild(QLabel, "sectionCardTitle").text() == "Appearance"
    assert card.layout().count() == 2
    assert card.layout().itemAt(1).widget() is content
