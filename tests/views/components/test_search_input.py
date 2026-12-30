from views.components.SearchInput import SearchInput


def test_search_input_sets_placeholder_and_clear_button(qtbot):
    search = SearchInput(name="appSearch", placeholder="Find an app")
    qtbot.addWidget(search)

    assert search.objectName() == "appSearch"
    assert search.placeholderText() == "Find an app"
    assert search.isClearButtonEnabled()
