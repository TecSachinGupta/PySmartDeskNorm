from PySide6.QtWidgets import QLabel

from views.components.StatCard import StatCard


def test_stat_card_exposes_value_and_optional_description(qtbot):
    card = StatCard(title="Tracked", value="3", description="Applications")
    qtbot.addWidget(card)

    assert card.findChild(QLabel, "statCardTitle").text() == "Tracked"
    assert card.value_label.text() == "3"
    assert card.findChild(QLabel, "statCardDescription").text() == "Applications"
    card.value_label.setText("4")
    assert card.value_label.text() == "4"
