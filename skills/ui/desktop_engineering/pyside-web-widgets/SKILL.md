---
name: pyside-web-widgets
description: Build production-grade, responsive web interfaces inside PySide6 Qt widgets using QWebEngineView, QWebEngineUrlSchemeHandler, QWebChannel, and strict lifecycle/security hygiene. Use when embedding HTML/CSS/JS, React, Vue, Tailwind, WebGL, or interactive dashboards inside PySide6/Qt, wiring typed Python-JS RPC bridges, building frameless or transparent web overlays, or troubleshooting QWebEngineView CORS, flickering, focus, garbage-collection, or Linux sandbox issues.
---

# pyside-web-widgets

Architect, embed, and ship modern web interfaces inside PySide6 `QWidget` / `QMainWindow` containers without falling into Chromium origin, garbage-collection, flickering, or security traps.

## When to Use

- Embedding HTML/CSS/JS, Tailwind, React, Vue, Vite SPAs, or WebGL/SVG canvases inside PySide6
- Serving local multi-file web assets cleanly via a custom `app://` `QWebEngineUrlSchemeHandler` or ephemeral loopback HTTP server
- Wiring typed, race-free bidirectional Python-to-JavaScript bridges over `QWebChannel`
- Implementing transparent or frameless web overlays with custom title-bar dragging and native Qt palette syncing
- Debugging `QWebEngineView` blank screens, `qwebchannel.js` failures, `acceptNavigationRequest` bypasses, GPU/multi-monitor flickering, or Linux/Docker crashes

## Architecture Decision: Pick the Right Serving Strategy

Choose the asset serving approach before writing code:

1. **Custom `QWebEngineUrlSchemeHandler` (`app://ui/...`) - Default for production SPAs**
   - Zero open TCP ports, zero firewall prompts, immune to port-collision races, and full same-origin support when configured properly.
   - **Critical rule:** Call `QWebEngineUrlScheme.registerScheme(scheme)` *before* instantiating `QApplication` (and before importing/initializing any WebEngine class). Late calls are silently ignored.
   - Always set these flags on the scheme for modern ES modules, Vite builds, and `fetch()`:
     - `QWebEngineUrlScheme.Flag.SecureScheme` (enables trustworthy context APIs)
     - `QWebEngineUrlScheme.Flag.CorsEnabled` (allows ES module imports across subpaths)
     - `QWebEngineUrlScheme.Flag.FetchApiAllowed` (enables `fetch()` and `XMLHttpRequest.send` with a body)
     - `Syntax.Host` with `defaultPort = QWebEngineUrlScheme.SpecialPort.PortUnspecified` (gives standard `app://ui/` same-origin behavior)
2. **Loopback HTTP Server (`127.0.0.1:0`) - Escape hatch for hot-reload dev or streaming media**
   - Bind strictly to `127.0.0.1` on port `0` (OS-assigned ephemeral port).
   - Never use raw `file://` URLs for multi-file ES module apps or SPAs because Chromium blocks `fetch()` and module scripts under opaque origins.
3. **`setHtml(html, baseUrl)` - Only for tiny self-contained snippets**
   - Always pass a non-empty `baseUrl` (e.g., `QUrl("app://ui/")`). Without it, Chromium assigns an `about:blank` origin and silently bypasses `QWebEnginePage.acceptNavigationRequest`.

## Core Implementation Workflow

1. **Register custom scheme at process startup**
   - Register `QWebEngineUrlScheme` immediately after imports, before `QApplication(sys.argv)`.
   - Install the `QWebEngineUrlSchemeHandler` subclass on a dedicated `QWebEngineProfile` (or `defaultProfile()`).
   - In `requestStarted(job)`, normalize the path, block directory traversal (`..` escaping the root `dist_dir`), infer the exact MIME type (`text/javascript` for `.js`/`.mjs`, `text/css`, `application/wasm`, etc.), and parent the `QBuffer` to `job` so Python GC does not free it mid-stream.

2. **Prevent PySide6 ownership & GC traps**
   - `QWebEnginePage.setWebChannel()` does **not** take ownership of the `QWebChannel` or registered `QObject` bridges. Always store them as instance attributes (`self.channel`, `self.bridge`) and pass `self` as parent.
   - Register all bridge objects *before* loading the page (`registerObject` after client initialization is ignored by Qt).

3. **Build a race-free `QWebChannel` bridge**
   - Subclass `QObject` and expose typed methods with `@Slot(..., result=...)` and push events with `Signal(...)`.
   - Load `qrc:/qtwebchannel/qwebchannel.js` in `index.html` (never copy stale CDN files).
   - Gate frontend rendering on `new QWebChannel(qt.webChannelTransport, ...)` completing, and pull initial state from Python (`await bridge.get_initial_state()`) rather than having Python blindly push state during `loadFinished`.
   - Use `channel.propertyUpdateInterval` (default 50ms) to batch high-frequency property updates instead of flooding IPC. For streaming logs or large deltas, emit explicit batched `Signal(str)` JSON payloads.
   - See `references/bridge_template.py` and `references/frontend_bridge.js` for copy-paste implementations.

4. **Lock down navigation, security, and external links**
   - Subclass `QWebEnginePage` and override `acceptNavigationRequest(url, nav_type, is_main_frame)`.
   - Allow navigation only to your app origin (`app://ui`). Intercept external `http://`/`https://` link clicks (`NavigationType.NavigationTypeLinkClicked`), open them in the user's OS browser via `QDesktopServices.openUrl(url)`, and return `False`.
   - Override `createWindow()` if your UI uses `target="_blank"` so clicks open externally instead of silently failing.

5. **Sync visual chrome, DPI, and transparency cleanly**
   - For transparent overlays over native Qt widgets: call `page.setBackgroundColor(Qt.GlobalColor.transparent)` and set `Qt.WidgetAttribute.WA_TranslucentBackground` on the host widget.
   - Sync Qt palette colors, font family, and dark/light theme mode into CSS custom properties (`document.documentElement.style.setProperty(...)`) on load and whenever Qt's palette changes.
   - Avoid putting `QWebEngineView` inside a Windows frameless window without testing snap/resize hit-testing: Chromium captures mouse events inside the viewport, so forward header drag clicks to `self.window().windowHandle().startSystemMove()` via a bridge slot.

6. **Clean lifecycle & debugging**
   - In `closeEvent`, disconnect bridge signals, detach/clear the view (`self.view.setPage(None)` or `deleteLater()`), and shut down any local HTTP server thread cleanly.
   - Only enable `QTWEBENGINE_REMOTE_DEBUGGING=9222` in dev builds (never in production) so you can inspect DOM, network MIME types, and console errors at `chrome://inspect`.

## Gotchas & Platform Notes

- **Windows multi-monitor / WebGL flickering**: Qt6 ANGLE synchronization can flicker when dragging a window across monitors or maximizing after initial creation. Ensure the main window is sized properly before showing or test `--use-angle=d3d11` / `--use-angle=gl` fallback via `QTWEBENGINE_CHROMIUM_FLAGS` if users report artifacts.
- **Linux/Ubuntu/Docker sandboxing**: Debian/Ubuntu AppArmor restricts unprivileged user namespaces, causing Chromium renderer crashes unless an AppArmor profile is supplied or (only as a last resort in isolated containers) `QTWEBENGINE_DISABLE_SANDBOX=1` is set. In Docker, increase `/dev/shm` above 64MB to prevent `SIGBUS`.
- **Memory & startup cost**: Each `QWebEngineView` spawns Chromium subprocesses. Reuse a single view with frontend routing/tabs rather than mounting dozens of hidden views.
- **Silent JS errors**: Override `QWebEnginePage.javaScriptConsoleMessage(level, message, line, source_id)` to route web console errors directly into Python's logger.
