from __future__ import annotations

import json
import mimetypes
from pathlib import Path
from typing import Any

from PySide6.QtCore import (
    QBuffer,
    QIODevice,
    QObject,
    QUrl,
    Qt,
    Signal,
    Slot,
)
from PySide6.QtGui import QDesktopServices
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtWebEngineCore import (
    QWebEnginePage,
    QWebEngineProfile,
    QWebEngineUrlRequestJob,
    QWebEngineUrlScheme,
    QWebEngineUrlSchemeHandler,
)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QVBoxLayout, QWidget

APP_SCHEME = b"app"
APP_HOST = "ui"
APP_ORIGIN = f"app://{APP_HOST}"


def register_app_scheme() -> None:
    """MUST be called before QApplication is instantiated."""
    scheme = QWebEngineUrlScheme(APP_SCHEME)
    scheme.setSyntax(QWebEngineUrlScheme.Syntax.Host)
    scheme.setDefaultPort(QWebEngineUrlScheme.SpecialPort.PortUnspecified)
    scheme.setFlags(
        QWebEngineUrlScheme.Flag.SecureScheme
        | QWebEngineUrlScheme.Flag.CorsEnabled
        | QWebEngineUrlScheme.Flag.FetchApiAllowed
    )
    QWebEngineUrlScheme.registerScheme(scheme)


class LocalDistSchemeHandler(QWebEngineUrlSchemeHandler):
    """Serves a built static web folder (e.g. Vite dist/) with zero open ports."""

    def __init__(self, dist_dir: Path, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self.dist_dir = dist_dir.resolve()
        mimetypes.add_type("text/javascript", ".js")
        mimetypes.add_type("text/javascript", ".mjs")
        mimetypes.add_type("application/wasm", ".wasm")

    def requestStarted(self, job: QWebEngineUrlRequestJob) -> None:
        url = job.requestUrl()
        rel_path = url.path().lstrip("/") or "index.html"
        target = (self.dist_dir / rel_path).resolve()

        # Prevent directory traversal outside dist_dir
        try:
            target.relative_to(self.dist_dir)
        except ValueError:
            job.fail(QWebEngineUrlRequestJob.Error.RequestDenied)
            return

        # SPA fallback for client-side routes without file extensions
        if not target.is_file() and "." not in Path(rel_path).name:
            target = self.dist_dir / "index.html"

        if not target.is_file():
            job.fail(QWebEngineUrlRequestJob.Error.UrlNotFound)
            return

        mime_type, _ = mimetypes.guess_type(str(target))
        content_type = (mime_type or "application/octet-stream").encode("ascii")

        data = target.read_bytes()
        buf = QBuffer(parent=job)  # Parent to job so GC keeps it alive
        buf.setData(data)
        buf.open(QIODevice.OpenModeFlag.ReadOnly)
        job.reply(content_type, buf)


class RestrictedWebPage(QWebEnginePage):
    """Restricts in-view navigation to app origin and logs JS console errors."""

    def __init__(self, profile: QWebEngineProfile, parent: QObject | None = None) -> None:
        super().__init__(profile, parent)

    def acceptNavigationRequest(
        self,
        url: QUrl,
        nav_type: QWebEnginePage.NavigationType,
        is_main_frame: bool,
    ) -> bool:
        if url.scheme() == APP_SCHEME.decode("ascii") and url.host() == APP_HOST:
            return True
        if nav_type == QWebEnginePage.NavigationType.NavigationTypeLinkClicked:
            QDesktopServices.openUrl(url)
        return False

    def createWindow(self, _window_type: QWebEnginePage.WebWindowType) -> QWebEnginePage | None:
        return None

    def javaScriptConsoleMessage(
        self,
        level: QWebEnginePage.JavaScriptConsoleMessageLevel,
        message: str,
        line_number: int,
        source_id: str,
    ) -> None:
        print(f"[WebConsole {level.name}] {source_id}:{line_number} - {message}")


class AppBridge(QObject):
    """Typed Python <-> JS RPC bridge exposed on QWebChannel."""

    state_changed = Signal(str)

    def __init__(self, widget: QWidget, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._widget = widget
        self._state: dict[str, Any] = {"theme": "dark", "count": 0}

    @Slot(result=str)
    def get_initial_state(self) -> str:
        return json.dumps(self._state)

    @Slot(str, result=str)
    def dispatch(self, action_json: str) -> str:
        action = json.loads(action_json)
        if action.get("type") == "increment":
            self._state["count"] += 1
        payload = json.dumps(self._state)
        self.state_changed.emit(payload)
        return payload

    @Slot()
    def start_window_drag(self) -> None:
        handle = self._widget.window().windowHandle()
        if handle is not None:
            handle.startSystemMove()


class WebWidget(QWidget):
    """Production-ready PySide6 widget hosting a local web UI."""

    def __init__(
        self,
        dist_dir: Path,
        transparent: bool = False,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        if transparent:
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.profile = QWebEngineProfile("app-profile", self)
        self.scheme_handler = LocalDistSchemeHandler(dist_dir, self)
        self.profile.installUrlSchemeHandler(APP_SCHEME, self.scheme_handler)

        self.page = RestrictedWebPage(self.profile, self)
        if transparent:
            self.page.setBackgroundColor(Qt.GlobalColor.transparent)

        self.bridge = AppBridge(self, self)
        self.channel = QWebChannel(self)
        self.channel.registerObject("bridge", self.bridge)
        self.page.setWebChannel(self.channel)

        self.view = QWebEngineView(self)
        self.view.setPage(self.page)
        layout.addWidget(self.view)

        self.view.load(QUrl(f"{APP_ORIGIN}/index.html"))

    def closeEvent(self, event: Any) -> None:
        self.page.setWebChannel(None)
        self.view.setPage(None)
        self.page.deleteLater()
        super().closeEvent(event)
