import sys
from PySide6.QtWidgets import QApplication
from core.config import ConfigManager
from core.logging_setup import configure_logging
from ui.main_window import MainWindow

def main() -> int:
    configure_logging()
    app = QApplication(sys.argv)
    app.setApplicationName("SYNTHESIS")
    app.setOrganizationName("SYNTHESIS Research")
    config = ConfigManager()
    window = MainWindow(config)
    window.show()
    return app.exec()

if __name__ == "__main__":
    raise SystemExit(main())
