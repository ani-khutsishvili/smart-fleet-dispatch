from __future__ import annotations
from __future__ import annotations

from PyQt6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)


from smart_fleet_dispatch.business.services import (
    AnalyticsService,
    DriverService,
    PassengerService,
    RideMatchingService,
    RideService,
)
from smart_fleet_dispatch.presentation.widgets.table_helpers import TableBinder
from smart_fleet_dispatch.presentation.widgets.web_panel import HtmlPanel
from smart_fleet_dispatch.utils.app_context import AppContext
from smart_fleet_dispatch.utils.chart_factory import ChartFactory
from smart_fleet_dispatch.utils.map_factory import FleetMapFactory


class Page(QWidget):
    def _title(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setStyleSheet("font-size: 22pt; font-weight: 700; margin-bottom: 8px;")
        return label

    def _alert(self, message: str) -> None:
        QMessageBox.warning(self, "Smart Fleet", message)

    def _style_table(self, table: QTableWidget) -> None:
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.verticalHeader().setVisible(False)


class DashboardPage(Page):
    def __init__(self, context: AppContext) -> None:
        super().__init__()
        self._context = context
        self._metrics = QGridLayout()
        self._active_table = QTableWidget()
        self._leaderboard = QTableWidget()
        self._active_table = QTableWidget()
        self._leaderboard = QTableWidget()
        self._style_table(self._active_table)
        self._style_table(self._leaderboard)
        layout = QVBoxLayout(self)
        layout.addWidget(self._title("Dispatcher Dashboard"))
        layout.addLayout(self._metrics)
        layout.addWidget(QLabel("Active Rides"))
        layout.addWidget(self._active_table)
        layout.addWidget(QLabel("Driver Leaderboard"))
        layout.addWidget(self._leaderboard)
        self.refresh()

    def refresh(self) -> None:
        while self._metrics.count():
            item = self._metrics.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        summary = self._context.ride_service.dashboard_summary()
        for index, (label, value) in enumerate(
            [
                ("Active rides", summary["active_rides"]),
                ("Available drivers", summary["available_drivers"]),
                ("Pending requests", summary["pending_requests"]),
                ("Total revenue", f"${summary['total_revenue']:,.2f}"),
            ]
        ):
            box = QGroupBox(label)
            box_layout = QVBoxLayout(box)
            metric = QLabel(str(value))
            metric.setStyleSheet("font-size: 22pt; font-weight: 700;")
            box_layout.addWidget(metric)
            self._metrics.addWidget(box, 0, index)
        TableBinder.bind(
            self._active_table,
            ["ID", "Driver", "Passenger", "Start", "Distance", "Price", "Status"],
            [[r["id"], r["driver_name"], r["passenger_name"], r["start_time"], r["distance"], r["price"], r["status"]] for r in self._context.ride_service.active_rides()],
        )
        TableBinder.bind(
            self._leaderboard,
            ["Rank", "Driver", "Revenue", "Completed", "Avg Rating"],
            [[r["driver_rank"], r["name"], f"${r['revenue']:,.2f}", r["completed_rides"], r["average_rating"]] for r in self._context.analytics_service.driver_leaderboard(10)],
        )


class DriverPage(Page):
    def __init__(self, service: DriverService) -> None:
        super().__init__()
        self._service = service
        self._table = QTableWidget()
        self._name = QLineEdit()
        self._rating = QDoubleSpinBox()
        self._rating.setRange(0, 5)
        self._rating.setSingleStep(0.1)
        self._rating.setValue(4.7)
        self._status = QComboBox()
        self._status.addItems(["available", "busy", "offline"])
        self._x = QDoubleSpinBox()
        self._y = QDoubleSpinBox()
        self._table = QTableWidget()
        self._style_table(self._table)
        for control, value in [(self._x, 41.7151), (self._y, 44.8271)]:
            control.setRange(-180, 180)
            control.setDecimals(6)
            control.setValue(value)
        layout = QVBoxLayout(self)
        layout.addWidget(self._title("Driver Management"))
        form = QFormLayout()
        form.addRow("Name", self._name)
        form.addRow("Rating", self._rating)
        form.addRow("Status", self._status)
        form.addRow("Current X", self._x)
        form.addRow("Current Y", self._y)
        add = QPushButton("Add Driver")
        add.clicked.connect(self._add)
        layout.addLayout(form)
        layout.addWidget(add)
        layout.addWidget(self._table)
        self.refresh()

    def _add(self) -> None:
        try:
            self._service.create_driver(self._name.text(), self._rating.value(), self._status.currentText(), self._x.value(), self._y.value())
            self._name.clear()
            self.refresh()
        except Exception as exc:
            self._alert(str(exc))

    def refresh(self) -> None:
        TableBinder.bind(
            self._table,
            ["ID", "Name", "Rating", "Status", "X", "Y"],
            [[d.id, d.name, d.rating, d.status, d.current_x, d.current_y] for d in self._service.list_drivers()],
        )


class PassengerPage(Page):
    def __init__(self, service: PassengerService) -> None:
        super().__init__()
        self._service = service
        self._table = QTableWidget()
        self._name = QLineEdit()
        self._phone = QLineEdit()
        self._table = QTableWidget()
        self._style_table(self._table)
        layout = QVBoxLayout(self)
        layout.addWidget(self._title("Passenger Management"))
        form = QFormLayout()
        form.addRow("Name", self._name)
        form.addRow("Phone", self._phone)
        add = QPushButton("Add Passenger")
        add.clicked.connect(self._add)
        layout.addLayout(form)
        layout.addWidget(add)
        layout.addWidget(self._table)
        self.refresh()

    def _add(self) -> None:
        try:
            self._service.create_passenger(self._name.text(), self._phone.text())
            self._name.clear()
            self._phone.clear()
            self.refresh()
        except Exception as exc:
            self._alert(str(exc))

    def refresh(self) -> None:
        TableBinder.bind(
            self._table,
            ["ID", "Name", "Phone"],
            [[p.id, p.name, p.phone] for p in self._service.list_passengers()],
        )


class RideRequestPage(Page):
    def __init__(self, ride_service: RideService, matching_service: RideMatchingService) -> None:
        super().__init__()
        self._ride_service = ride_service
        self._matching_service = matching_service
        self._table = QTableWidget()
        self._ranking_table = QTableWidget()
        self._passenger_id = QSpinBox()
        self._passenger_id.setMaximum(1_000_000)
        self._request_id = QSpinBox()
        self._request_id.setMaximum(1_000_000)
        self._pickup_x = self._coord(41.7151)
        self._pickup_y = self._coord(44.8271)
        self._dest_x = self._coord(41.74)
        self._dest_y = self._coord(44.79)
        self._table = QTableWidget()
        self._ranking_table = QTableWidget()
        self._style_table(self._table)
        self._style_table(self._ranking_table)
        layout = QVBoxLayout(self)
        layout.addWidget(self._title("Ride Requests & Driver Assignment"))
        form = QFormLayout()
        form.addRow("Passenger ID", self._passenger_id)
        form.addRow("Pickup X", self._pickup_x)
        form.addRow("Pickup Y", self._pickup_y)
        form.addRow("Destination X", self._dest_x)
        form.addRow("Destination Y", self._dest_y)
        create = QPushButton("Create Request")
        create.clicked.connect(self._create)
        rank = QPushButton("Rank Drivers For Request ID")
        rank.clicked.connect(self._rank)
        assign = QPushButton("Assign Best Driver")
        assign.clicked.connect(self._assign_best)
        actions = QHBoxLayout()
        actions.addWidget(create)
        actions.addWidget(QLabel("Request ID"))
        actions.addWidget(self._request_id)
        actions.addWidget(rank)
        actions.addWidget(assign)
        layout.addLayout(form)
        layout.addLayout(actions)
        layout.addWidget(QLabel("Pending Requests"))
        layout.addWidget(self._table)
        layout.addWidget(QLabel("Driver Ranking"))
        layout.addWidget(self._ranking_table)
        def _on_request_selected(row: int, _col: int) -> None:
            item = self._table.item(row, 0)
            if item and item.text().isdigit():
                self._request_id.setValue(int(item.text()))
                self._rank()

        self._table.cellClicked.connect(_on_request_selected)
        self.refresh()

    def _coord(self, value: float) -> QDoubleSpinBox:
        control = QDoubleSpinBox()
        control.setRange(-180, 180)
        control.setDecimals(6)
        control.setValue(value)
        return control

    def _create(self) -> None:
        try:
            self._ride_service.create_request(self._passenger_id.value(), self._pickup_x.value(), self._pickup_y.value(), self._dest_x.value(), self._dest_y.value())
            self.refresh()
        except Exception as exc:
            self._alert(str(exc))

    def _rank(self) -> None:
        try:
            ranking = self._matching_service.rank_drivers_for_request(self._request_id.value())[:10]
            TableBinder.bind(self._ranking_table, ["Driver ID", "Score", "Distance", "Active Rides", "Rating"], [[c.driver_id, c.score, c.distance, c.active_rides, c.rating] for c in ranking])
        except Exception as exc:
            self._alert(str(exc))

    def _assign_best(self) -> None:
        try:
            best = self._matching_service.best_driver_for_request(self._request_id.value())
            if best is None:
                raise ValueError("No available drivers.")
            self._ride_service.assign_driver(self._request_id.value(), best.driver_id)
            self.refresh()
            self._rank()
        except Exception as exc:
            self._alert(str(exc))

    def refresh(self) -> None:
        requests = self._ride_service.pending_requests()
        TableBinder.bind(
            self._table,
            ["ID", "Passenger", "Pickup X", "Pickup Y", "Destination X", "Destination Y", "Requested", "Status"],
            [[r.id, r.passenger_id, r.pickup_x, r.pickup_y, r.destination_x, r.destination_y, r.request_time, r.status] for r in requests],
        )


class AnalyticsPage(Page):
    def __init__(self, service: AnalyticsService) -> None:
        super().__init__()
        self._service = service
        self._leaderboard = QTableWidget()
        self._style_table(self._leaderboard)
        self._leaderboard.setMinimumHeight(240)

        self._revenue = HtmlPanel()
        self._rides = HtmlPanel()
        self._utilization = HtmlPanel()
        for chart in (self._revenue, self._rides, self._utilization):
            chart.setMinimumHeight(320)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.addWidget(self._title("Fleet Analytics"))
        layout.addWidget(QLabel("Driver Leaderboard"))
        layout.addWidget(self._leaderboard)
        layout.addWidget(QLabel("Revenue Trend"))
        layout.addWidget(self._revenue)
        layout.addWidget(QLabel("Ride Counts"))
        layout.addWidget(self._rides)
        layout.addWidget(QLabel("Driver Utilization"))
        layout.addWidget(self._utilization)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setWidget(content)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)
        self.refresh()

    def refresh(self) -> None:
        TableBinder.bind(
            self._leaderboard,
            ["Rank", "Driver", "Revenue", "Completed", "Avg Rating"],
            [[r["driver_rank"], r["name"], f"${r['revenue']:,.2f}", r["completed_rides"], r["average_rating"]] for r in self._service.driver_leaderboard(20)],
        )
        self._revenue.set_html(ChartFactory.revenue_trend(self._service.revenue("daily")))
        self._rides.set_html(ChartFactory.ride_counts(self._service.ride_counts()))
        self._utilization.set_html(ChartFactory.utilization(self._service.utilization()))


class MapPage(Page):
    def __init__(self, driver_service: DriverService, ride_service: RideService) -> None:
        super().__init__()
        self._driver_service = driver_service
        self._ride_service = ride_service
        self._map = HtmlPanel()
        layout = QVBoxLayout(self)
        layout.addWidget(self._title("Fleet Map"))
        layout.addWidget(self._map)
        self.refresh()

    def refresh(self) -> None:
        html = FleetMapFactory.create_html(self._driver_service.list_drivers(), self._ride_service.pending_requests())
        self._map.set_html(html)

