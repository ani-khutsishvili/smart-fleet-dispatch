from __future__ import annotations

from PyQt6.QtWidgets import QTextBrowser

try:
    from PyQt6.QtWebEngineWidgets import QWebEngineView
except Exception:  # pragma: no cover - depends on optional QtWebEngine package.
    QWebEngineView = None


class HtmlPanel(QTextBrowser if QWebEngineView is None else QWebEngineView):
    """Displays Plotly/Folium HTML with a graceful fallback if QtWebEngine is missing."""

    def set_html(self, html: str) -> None:
        if QWebEngineView is None:
            self.setHtml(html)
        else:
            self.setHtml(html)

