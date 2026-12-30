import app as app_module


def test_main_initializes_and_returns_qt_exit_code(monkeypatch):
    events = []

    class FakeApplication:
        def __init__(self, arguments):
            events.append("application")

        def exec(self):
            events.append("exec")
            return 23

    class FakeTheme:
        def apply(self, application):
            events.append("theme")

    class FakeWindow:
        def __init__(self):
            events.append("window")
            self.theme = FakeTheme()
            self.settings = {"app_name": "Test"}
            self.theme_name = "bright"

        def show(self):
            events.append("show")

    class FakeLogger:
        def info(self, *_args):
            events.append("log")

    monkeypatch.setattr(app_module, "configure_logging", lambda: events.append("logging"))
    monkeypatch.setattr(app_module, "get_logger", lambda _name: FakeLogger())
    monkeypatch.setattr(app_module, "QApplication", FakeApplication)
    monkeypatch.setattr(app_module, "MainWindow", FakeWindow)

    assert app_module.main() == 23
    assert events == ["logging", "application", "window", "theme", "log", "show", "exec"]
