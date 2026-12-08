from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from smart_fleet_dispatch.presentation.windows.pages import (
    AnalyticsPage,
    DashboardPage,
    DriverPage,
    MapPage,
    PassengerPage,
    RideRequestPage,
)
from smart_fleet_dispatch.utils.app_context import AppContext


class MainWindow(QMainWindow):
    def __init__(self, context: AppContext) -> None:
        super().__init__()
        self._context = context
        self.setWindowTitle("Smart Fleet Dispatch & Analytics Platform")
        self.resize(1440, 900)
        self._stack = QStackedWidget()
        self._navigation = QListWidget()
        self._pages: list[QWidget] = []
        self._build_ui()
        self._apply_styles()

    def _build_ui(self) -> None:
        root = QWidget()
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)

        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(18, 18, 18, 18)
        title = QLabel("Smart Fleet")
        title.setObjectName("brand")
        subtitle = QLabel("Dispatch & Analytics")
        subtitle.setObjectName("subtitle")
        sidebar_layout.addWidget(title)
        sidebar_layout.addWidget(subtitle)
        sidebar_layout.addSpacing(18)
        self._navigation.currentRowChanged.connect(self._stack.setCurrentIndex)
        sidebar_layout.addWidget(self._navigation)
        refresh = QPushButton("Refresh Current Page")
        refresh.clicked.connect(self._refresh_current)
        sidebar_layout.addWidget(refresh)
        root_layout.addWidget(sidebar, 0)

        for label, page in [
            ("Dashboard", DashboardPage(self._context)),
            ("Drivers", DriverPage(self._context.driver_service)),
            ("Passengers", PassengerPage(self._context.passenger_service)),
            ("Ride Requests", RideRequestPage(self._context.ride_service, self._context.matching_service)),
            ("Analytics", AnalyticsPage(self._context.analytics_service)),
            ("Map", MapPage(self._context.driver_service, self._context.ride_service)),
        ]:
            item = QListWidgetItem(label)
            item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter)
            self._navigation.addItem(item)
            self._stack.addWidget(page)
            self._pages.append(page)

        root_layout.addWidget(self._stack, 1)
        self.setCentralWidget(root)
        self._navigation.setCurrentRow(0)

    def _refresh_current(self) -> None:
        page = self._stack.currentWidget()
        refresh = getattr(page, "refresh", None)
        if callable(refresh):
            refresh()

    def _apply_styles(self) -> None:
        self.setStyleSheet(
            """
            QMainWindow, QWidget { background: #f6f7f9; color: #20242c; font-family: Segoe UI; font-size: 11pt; }
            #sidebar { background: #18212f; min-width: 245px; max-width: 245px; }
            #brand { background: transparent; color: #ffffff; font-size: 23pt; font-weight: 700; }
            #subtitle { background: transparent; color: #8fb4d9; font-size: 10pt; }
            QListWidget { background: transparent; color: #dce5ee; border: 0; outline: 0; }
            QListWidget::item { padding: 13px 10px; border-radius: 6px; }
            QListWidget::item:selected { background: #2f80ed; color: white; }
            QPushButton { background: #2f80ed; color: white; border: 0; padding: 9px 12px; border-radius: 6px; }
            QPushButton:hover { background: #1f6fd4; }
            QLineEdit, QDoubleSpinBox, QSpinBox, QComboBox { background: white; border: 1px solid #ccd4df; padding: 6px; border-radius: 4px; }
            QTableWidget { background: white; border: 1px solid #d9dee7; gridline-color: #edf0f5; }
            QHeaderView::section { background: #edf1f6; padding: 7px; border: 0; font-weight: 600; }
            """
        )

