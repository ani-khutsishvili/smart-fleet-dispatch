from __future__ import annotations

import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication

from smart_fleet_dispatch.presentation.windows import MainWindow
from smart_fleet_dispatch.utils.app_context import AppContextFactory
from smart_fleet_dispatch.utils.demo_data import DemoDataSeeder


class SmartFleetApplication:
    def __init__(self, database_path: Path) -> None:
        self._database_path = database_path

    def run(self) -> int:
        qt_app = QApplication(sys.argv)
        context = AppContextFactory.create(self._database_path)
        DemoDataSeeder(context.database).seed_if_empty()
        window = MainWindow(context)
        window.show()
        return qt_app.exec()


def main() -> int:
    database_path = Path(__file__).resolve().parents[1] / "smart_fleet.sqlite3"
    return SmartFleetApplication(database_path).run()


if __name__ == "__main__":
    raise SystemExit(main())

