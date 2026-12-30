from views.components.TextInput import TextInput


def test_text_input_sets_initial_value_and_placeholder(qtbot):
    text_input = TextInput(name="creditsMessage", placeholder="Optional message", text="Hello")
    qtbot.addWidget(text_input)

    assert text_input.objectName() == "creditsMessage"
    assert text_input.placeholderText() == "Optional message"
    assert text_input.text() == "Hello"
