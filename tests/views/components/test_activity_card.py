from PySide6.QtWidgets import QLabel

from views.components.ActivityCard import ActivityCard


def test_activity_card_renders_entries_and_timestamps(qtbot):
    card = ActivityCard(
        title="Recent",
        entries=[{"text": "Updated project", "timestamp": "2 min ago"}],
    )
    qtbot.addWidget(card)

    assert card.findChild(QLabel, "activityCardTitle").text() == "Recent"
    assert "Updated project" in [label.text() for label in card.findChildren(QLabel)]
    assert card.findChild(QLabel, "activityCardTimestamp").text() == "2 min ago"
