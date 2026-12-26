import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication
from PySide6.QtUiTools import QUiLoader


if __name__ == "__main__":
    app = QApplication(sys.argv)

    loader = QUiLoader()

    ui_path = Path(__file__).parent / "views" / "weatherOverview.ui"

    window = loader.load(str(ui_path))

    if window is None:
        raise RuntimeError(loader.errorString())

    window.show()

    sys.exit(app.exec())