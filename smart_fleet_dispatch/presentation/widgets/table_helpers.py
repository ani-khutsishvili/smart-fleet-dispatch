from __future__ import annotations

from PyQt6.QtWidgets import QTableWidget, QTableWidgetItem


class TableBinder:
    @staticmethod
    def bind(table: QTableWidget, headers: list[str], rows: list[list[object]]) -> None:
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.setRowCount(len(rows))
        for row_index, row in enumerate(rows):
            for column_index, value in enumerate(row):
                table.setItem(row_index, column_index, QTableWidgetItem("" if value is None else str(value)))
        table.resizeColumnsToContents()

