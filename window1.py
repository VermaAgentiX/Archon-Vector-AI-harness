"""PySide6 Sci-Fi GUI window (Window1) loading form1.ui and responsive data/ SVGs."""

from __future__ import annotations

import datetime
import html
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PySide6.QtCore import QFile, QIODevice, QObject, Qt, QTimer, Signal, Slot
from PySide6.QtGui import QColor, QKeySequence, QPixmap, QShortcut
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import (
    QAbstractItemView,
    QButtonGroup,
    QComboBox,
    QFrame,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QSlider,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

try:
    from PySide6.QtWebEngineWidgets import QWebEngineView

    HAS_WEBENGINE = True
except Exception:
    QWebEngineView = None  # type: ignore[assignment,misc]
    HAS_WEBENGINE = False


@dataclass(frozen=True)
class ThemeSpec:
    name: str
    label: str
    bg_root: str
    bg_panel: str
    bg_card: str
    accent: str
    emerald: str
    violet: str
    amber: str
    danger: str
    text_primary: str
    text_muted: str
    border: str


THEMES: dict[str, ThemeSpec] = {
    "obsidian_neural": ThemeSpec(
        name="obsidian_neural",
        label="OBSIDIAN NEURAL",
        bg_root="#050608",
        bg_panel="#080B11",
        bg_card="#0C111A",
        accent="#58A6FF",
        emerald="#10F5A0",
        violet="#8B7CFF",
        amber="#FFB454",
        danger="#F43F5E",
        text_primary="#F1F5F9",
        text_muted="#7A899E",
        border="#1B2433",
    ),
    "crimson_kernel": ThemeSpec(
        name="crimson_kernel",
        label="CRIMSON KERNEL",
        bg_root="#050507",
        bg_panel="#0A090C",
        bg_card="#110D12",
        accent="#F43F5E",
        emerald="#10F5A0",
        violet="#A855F7",
        amber="#FB923C",
        danger="#FF1744",
        text_primary="#F8FAFC",
        text_muted="#8A7680",
        border="#2A1820",
    ),
    "cyber_cyan": ThemeSpec(
        name="cyber_cyan",
        label="CYBER CYAN",
        bg_root="#040911",
        bg_panel="#08111E",
        bg_card="#0C182A",
        accent="#00F0FF",
        emerald="#00FF9F",
        violet="#818CF8",
        amber="#FFB020",
        danger="#FF2A6D",
        text_primary="#E2F4FF",
        text_muted="#6E94B2",
        border="#14324D",
    ),
    "amber_breaker": ThemeSpec(
        name="amber_breaker",
        label="AMBER BREAKER",
        bg_root="#090704",
        bg_panel="#110D07",
        bg_card="#181209",
        accent="#FFB454",
        emerald="#34D399",
        violet="#F97316",
        amber="#FDE68A",
        danger="#FF3B30",
        text_primary="#FFF3DB",
        text_muted="#A3875D",
        border="#362611",
    ),
}


def build_stylesheet(t: ThemeSpec) -> str:
    """Build sleek dark-obsidian sci-fi QSS matching the reference HUDs."""
    return f"""
    QMainWindow, QWidget {{
        background-color: {t.bg_root};
        color: {t.text_primary};
        font-family: "Cascadia Mono", "Consolas", "Segoe UI", monospace;
        font-size: 12px;
    }}
    QScrollArea, QScrollArea > QWidget > QWidget {{
        background-color: transparent;
        border: none;
    }}
    QFrame#sidebarFrame, QFrame#topBarFrame, QFrame#eventDockFrame {{
        background-color: {t.bg_panel};
        border: 1px solid {t.border};
        border-radius: 10px;
    }}
    QFrame#kpiCard1, QFrame#kpiCard2, QFrame#kpiCard3, QFrame#kpiCard4,
    QFrame#cardAudio, QFrame#cardDisplay, QFrame#cardLauncher, QFrame#cardPower,
    QFrame#cardClipboard, QFrame#cardShell, QFrame#cardMcpCfg, QFrame#alertFrame {{
        background-color: {t.bg_card};
        border: 1px solid {t.border};
        border-radius: 10px;
    }}
    QFrame#heroSvgContainer, QFrame#agentFlowSvgContainer,
    QFrame#telemetryCoreSvgContainer, QFrame#resourceSankeySvgContainer,
    QFrame#mcpBusSvgContainer {{
        background-color: {t.bg_root};
        border: 1px solid {t.border};
        border-radius: 12px;
    }}
    QLabel#lblBrandTitle {{
        font-family: "Segoe UI", sans-serif;
        font-size: 17px;
        font-weight: 800;
        color: {t.text_primary};
        letter-spacing: 1px;
        background: transparent;
    }}
    QLabel#lblBrandSub, QLabel#lblHostMeta, QLabel#lblKpiCpuSub,
    QLabel#lblKpiRamSub, QLabel#lblKpiNetSub, QLabel#lblKpiMcpSub,
    QLabel#lblSideCpu, QLabel#lblSideRam, QLabel#lblSideDisk {{
        color: {t.text_muted};
        font-size: 10.5px;
        background: transparent;
    }}
    QLabel#lblNavWorkspace, QLabel#lblNavSystems, QLabel#lblSideTelemetry,
    QLabel#lblKpi1Head, QLabel#lblKpi2Head, QLabel#lblKpi3Head, QLabel#lblKpi4Head,
    QLabel#lblAudioTag, QLabel#lblOpticsTag, QLabel#lblLaunchTag, QLabel#lblPowerTag,
    QLabel#lblProcHeader, QLabel#lblWinHeader, QLabel#lblClipHeader, QLabel#lblShellHeader,
    QLabel#lblEventStream {{
        color: {t.accent};
        font-size: 10px;
        font-weight: bold;
        letter-spacing: 1.5px;
        background: transparent;
    }}
    QLabel#lblStatusOnline {{
        color: {t.emerald};
        font-size: 13px;
        font-weight: bold;
        letter-spacing: 1.2px;
        background: transparent;
    }}
    QLabel#lblKpiCpu, QLabel#lblKpiRam, QLabel#lblKpiNet, QLabel#lblKpiMcp {{
        font-family: "Segoe UI", sans-serif;
        font-size: 21px;
        font-weight: bold;
        color: {t.text_primary};
        background: transparent;
    }}
    QPushButton {{
        background-color: {t.bg_panel};
        color: {t.text_primary};
        border: 1px solid {t.border};
        border-radius: 7px;
        padding: 7px 11px;
        font-weight: 600;
    }}
    QPushButton:hover {{
        border: 1px solid {t.accent};
        color: {t.accent};
        background-color: {t.bg_card};
    }}
    QPushButton:pressed {{
        background-color: {t.accent};
        color: {t.bg_root};
    }}
    QPushButton#btnNavCommand, QPushButton#btnNavTopology,
    QPushButton#btnNavProcesses, QPushButton#btnNavTerminal, QPushButton#btnNavMcp {{
        text-align: left;
        padding: 9px 12px;
        border-radius: 8px;
        border: 1px solid transparent;
        background-color: transparent;
        color: {t.text_muted};
    }}
    QPushButton#btnNavCommand:hover, QPushButton#btnNavTopology:hover,
    QPushButton#btnNavProcesses:hover, QPushButton#btnNavTerminal:hover, QPushButton#btnNavMcp:hover {{
        background-color: {t.bg_card};
        color: {t.text_primary};
        border: 1px solid {t.border};
    }}
    QPushButton#btnNavCommand:checked, QPushButton#btnNavTopology:checked,
    QPushButton#btnNavProcesses:checked, QPushButton#btnNavTerminal:checked, QPushButton#btnNavMcp:checked {{
        background-color: {t.bg_card};
        color: {t.emerald};
        border: 1px solid {t.emerald};
    }}
    QPushButton#btnScreenshot, QPushButton#btnLaunchTarget, QPushButton#btnPowerLock,
    QPushButton#btnWriteClip, QPushButton#btnRunShell, QPushButton#btnCopyMcpConfig {{
        border: 1px solid {t.accent};
        color: {t.accent};
    }}
    QPushButton#btnKillProc, QPushButton#btnWinClose,
    QPushButton#btnPowerRestart, QPushButton#btnPowerShutdown {{
        border: 1px solid {t.danger};
        color: {t.danger};
    }}
    QPushButton#btnKillProc:hover, QPushButton#btnWinClose:hover,
    QPushButton#btnPowerRestart:hover, QPushButton#btnPowerShutdown:hover {{
        background-color: {t.danger};
        color: #FFFFFF;
    }}
    QPushButton#btnMute:checked {{
        background-color: {t.emerald};
        color: {t.bg_root};
        border: 1px solid {t.emerald};
    }}
    QSlider::groove:horizontal {{
        height: 6px;
        background: {t.bg_root};
        border: 1px solid {t.border};
        border-radius: 3px;
    }}
    QSlider::sub-page:horizontal {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {t.emerald}, stop:1 {t.accent});
        border-radius: 3px;
    }}
    QSlider::handle:horizontal {{
        background: {t.text_primary};
        border: 2px solid {t.accent};
        width: 14px;
        margin: -5px 0;
        border-radius: 7px;
    }}
    QProgressBar {{
        background-color: {t.bg_root};
        border: 1px solid {t.border};
        border-radius: 3px;
        height: 7px;
    }}
    QProgressBar::chunk {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {t.emerald}, stop:1 {t.accent});
        border-radius: 2px;
    }}
    QLineEdit, QPlainTextEdit, QComboBox {{
        background-color: {t.bg_root};
        color: {t.text_primary};
        border: 1px solid {t.border};
        border-radius: 6px;
        padding: 6px 9px;
    }}
    QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus {{
        border: 1px solid {t.accent};
    }}
    QTableWidget {{
        background-color: {t.bg_root};
        alternate-background-color: {t.bg_card};
        gridline-color: {t.border};
        border: 1px solid {t.border};
        border-radius: 6px;
    }}
    QHeaderView::section {{
        background-color: {t.bg_panel};
        color: {t.accent};
        border: 1px solid {t.border};
        padding: 6px;
        font-size: 10px;
        font-weight: bold;
    }}
    QScrollBar:vertical {{
        background: {t.bg_root};
        width: 7px;
    }}
    QScrollBar::handle:vertical {{
        background: {t.border};
        border-radius: 3px;
        min-height: 24px;
    }}
    """


class ResponsiveSvgView(QWidget):
    """Responsive animated SVG container powered by QWebEngineView with QSvgWidget fallback."""

    def __init__(self, svg_path: Path, bg_hex: str = "#050608", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.svg_path = svg_path
        self.bg_hex = bg_hex
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)

        self._web = None
        self._svg_fallback = None
        if HAS_WEBENGINE and QWebEngineView is not None:
            view = QWebEngineView(self)
            view.setContextMenuPolicy(Qt.NoContextMenu)
            view.page().setBackgroundColor(QColor(bg_hex))
            view.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            lay.addWidget(view)
            self._web = view
        else:
            fb = QSvgWidget(self)
            fb.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            lay.addWidget(fb)
            self._svg_fallback = fb

        self.reload_svg(bg_hex)

    def reload_svg(self, bg_hex: str | None = None) -> None:
        if bg_hex:
            self.bg_hex = bg_hex
        if not self.svg_path.exists():
            return
        raw = self.svg_path.read_text(encoding="utf-8")

        if self._web is not None:
            # Ensure SVG fills its container responsively while preserving aspect ratio
            if "preserveAspectRatio" not in raw[:600]:
                raw = raw.replace("<svg ", '<svg preserveAspectRatio="xMidYMid meet" ', 1)
            raw = re.sub(r'(<svg[^>]*?)\s+width="[^"]+"', r"\1", raw, count=1)
            raw = re.sub(r'(<svg[^>]*?)\s+height="[^"]+"', r"\1", raw, count=1)
            doc = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8"/>
<style>
  html, body {{
    margin: 0; padding: 0; width: 100%; height: 100%;
    background: {html.escape(self.bg_hex)};
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  svg {{
    width: 100vw !important;
    height: 100vh !important;
    display: block;
  }}
</style>
</head>
<body>{raw}</body>
</html>"""
            self._web.page().setBackgroundColor(QColor(self.bg_hex))
            self._web.setHtml(doc)
        elif self._svg_fallback is not None:
            self._svg_fallback.load(str(self.svg_path))

    def set_svg_text(self, element_id: str, text_value: str) -> None:
        """Update a specific SVG <text> element live without reloading the animation."""
        if self._web is not None:
            js = (
                f"var el = document.getElementById({json.dumps(element_id)});"
                f"if (el) el.textContent = {json.dumps(text_value)};"
            )
            self._web.page().runJavaScript(js)


class DashboardBridge(QObject):
    """Thread-safe Qt signal bridge connecting FastMCP tools to Window1."""

    log_event = Signal(str, str)
    theme_requested = Signal(str)
    tab_requested = Signal(str)
    alert_requested = Signal(str, str)
    volume_synced = Signal(int, bool)
    brightness_synced = Signal(int)
    screenshot_captured = Signal(str)
    command_executed = Signal(str, str)
    mcp_call_recorded = Signal(str, int)
    processes_refresh_requested = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.current_theme = "obsidian_neural"
        self.current_tab = "command"
        self.mcp_online = False
        self.mcp_port = 8765
        self.total_mcp_calls = 0
        self.tool_counts: dict[str, int] = {}

    def record_mcp_call(self, tool_name: str, summary: str = "") -> None:
        self.total_mcp_calls += 1
        self.tool_counts[tool_name] = self.tool_counts.get(tool_name, 0) + 1
        self.mcp_call_recorded.emit(tool_name, self.total_mcp_calls)
        self.log_event.emit("MCP", f"{tool_name} -> {summary}" if summary else tool_name)

    def snapshot(self) -> dict[str, Any]:
        return {
            "theme": self.current_theme,
            "tab": self.current_tab,
            "mcp_online": self.mcp_online,
            "mcp_port": self.mcp_port,
            "total_mcp_calls": self.total_mcp_calls,
            "tool_counts": dict(self.tool_counts),
        }


class Window1(QMainWindow):
    """Main NEXUS-OS Sci-Fi Controller Window backed by form2.ui / form1.ui & data/ SVGs."""

    TAB_INDEX = {"command": 0, "topology": 1, "processes": 2, "mcp": 3}
    TAB_ALIASES = {"command": 0, "topology": 1, "processes": 2, "terminal": 3, "automation": 3, "mcp": 3}

    def __init__(
        self,
        controller: Any,
        bridge: DashboardBridge,
        base_dir: Path,
        mcp_server: Any | None = None,
    ) -> None:
        super().__init__()
        self.controller = controller
        self.bridge = bridge
        self.base_dir = base_dir
        self.data_dir = base_dir / "data"
        self.mcp_server = mcp_server
        self.theme: ThemeSpec = THEMES["obsidian_neural"]
        self._syncing = False
        self._last_tool = "STANDBY"

        self._initial_theme_applied = False
        self._load_ui_form()
        self._mount_responsive_svgs()
        self._wire_ui_events()
        self._connect_bridge_signals()
        self._apply_theme("obsidian_neural")
        self._initial_theme_applied = True
        self._refresh_hardware_controls()
        self._refresh_telemetry()
        self._refresh_processes()
        self._refresh_windows()
        self._populate_mcp_panel()

        if self.mcp_server is not None:
            self.mcp_server.start()

        self._telemetry_timer = QTimer(self)
        self._telemetry_timer.timeout.connect(self._refresh_telemetry)
        self._telemetry_timer.start(1200)

        self._clock_timer = QTimer(self)
        self._clock_timer.timeout.connect(self._tick_clock)
        self._clock_timer.start(1000)
        self._tick_clock()

    def _load_ui_form(self) -> None:
        ui_path = self.base_dir / ("form2.ui" if (self.base_dir / "form2.ui").exists() else "form1.ui")
        ui_file = QFile(str(ui_path))
        if not ui_file.open(QIODevice.ReadOnly):
            raise RuntimeError(f"Unable to open {ui_path}")
        loader = QUiLoader()
        loaded = loader.load(ui_file)
        ui_file.close()
        if loaded is None:
            raise RuntimeError(f"QUiLoader failed to parse {ui_path}: {loader.errorString()}")

        self.setWindowTitle(loaded.windowTitle())
        self.resize(loaded.size())
        self._embedded_qss = loaded.styleSheet() or ""
        central = loaded.takeCentralWidget()
        self.setCentralWidget(central)
        loaded.deleteLater()

        # Bind all named widgets from form2.ui / form1.ui
        self.mainStack: QStackedWidget = self.findChild(QStackedWidget, "mainStack")
        self.alertFrame: QFrame = self.findChild(QFrame, "alertFrame")
        self.alertFrame.setVisible(False)
        self.lblAlertText: QLabel = self.findChild(QLabel, "lblAlertText")
        self.btnAckAlert: QPushButton = self.findChild(QPushButton, "btnAckAlert")
        self.eventDockFrame: QFrame = self.findChild(QFrame, "eventDockFrame")

        self.lblHostMeta: QLabel = self.findChild(QLabel, "lblHostMeta")
        self.editQuickCmd: QLineEdit = self.findChild(QLineEdit, "editQuickCmd")
        self.lblMcpPill: QLabel = self.findChild(QLabel, "lblMcpPill")
        self.lblClock: QLabel = self.findChild(QLabel, "lblClock")
        self.comboTheme: QComboBox = self.findChild(QComboBox, "comboTheme")
        self.btnToggleLog: QPushButton = self.findChild(QPushButton, "btnToggleLog")

        # Sidebar nav & telemetry
        self.btnNavCommand: QPushButton = self.findChild(QPushButton, "btnNavCommand")
        self.btnNavTopology: QPushButton = self.findChild(QPushButton, "btnNavTopology")
        self.btnNavProcesses: QPushButton = self.findChild(QPushButton, "btnNavProcesses")
        self.btnNavTerminal: QPushButton | None = self.findChild(QPushButton, "btnNavTerminal")
        self.btnNavMcp: QPushButton = self.findChild(QPushButton, "btnNavMcp")
        candidates = [
            self.btnNavCommand,
            self.btnNavTopology,
            self.btnNavProcesses,
            self.btnNavTerminal,
            self.btnNavMcp,
        ]
        self.nav_buttons = [b for b in candidates if b is not None]
        if len(self.nav_buttons) == 5:
            self.TAB_INDEX = {"command": 0, "topology": 1, "processes": 2, "automation": 3, "mcp": 4}
            self.TAB_ALIASES = {"command": 0, "topology": 1, "processes": 2, "terminal": 3, "automation": 3, "mcp": 4}
        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)
        for idx, btn in enumerate(self.nav_buttons):
            self.nav_group.addButton(btn, idx)

        self.lblSideCpu: QLabel = self.findChild(QLabel, "lblSideCpu")
        self.barSideCpu: QProgressBar = self.findChild(QProgressBar, "barSideCpu")
        self.lblSideRam: QLabel = self.findChild(QLabel, "lblSideRam")
        self.barSideRam: QProgressBar = self.findChild(QProgressBar, "barSideRam")
        self.lblSideDisk: QLabel = self.findChild(QLabel, "lblSideDisk")
        self.barSideDisk: QProgressBar = self.findChild(QProgressBar, "barSideDisk")
        self.lblSideMcp: QLabel = self.findChild(QLabel, "lblSideMcp")

        # KPI cards
        self.lblKpiCpu: QLabel = self.findChild(QLabel, "lblKpiCpu")
        self.lblKpiCpuSub: QLabel = self.findChild(QLabel, "lblKpiCpuSub")
        self.lblKpiRam: QLabel = self.findChild(QLabel, "lblKpiRam")
        self.lblKpiRamSub: QLabel = self.findChild(QLabel, "lblKpiRamSub")
        self.lblKpiNet: QLabel = self.findChild(QLabel, "lblKpiNet")
        self.lblKpiNetSub: QLabel = self.findChild(QLabel, "lblKpiNetSub")
        self.lblKpiMcp: QLabel = self.findChild(QLabel, "lblKpiMcp")
        self.lblKpiMcpSub: QLabel = self.findChild(QLabel, "lblKpiMcpSub")

        # Controls
        self.lblVolValue: QLabel = self.findChild(QLabel, "lblVolValue")
        self.volSlider: QSlider = self.findChild(QSlider, "volSlider")
        self.btnMute: QPushButton = self.findChild(QPushButton, "btnMute")
        self.btnMediaPrev: QPushButton = self.findChild(QPushButton, "btnMediaPrev")
        self.btnMediaPlay: QPushButton = self.findChild(QPushButton, "btnMediaPlay")
        self.btnMediaNext: QPushButton = self.findChild(QPushButton, "btnMediaNext")
        self.btnMediaStop: QPushButton = self.findChild(QPushButton, "btnMediaStop")

        self.lblBrightValue: QLabel = self.findChild(QLabel, "lblBrightValue")
        self.brightSlider: QSlider = self.findChild(QSlider, "brightSlider")
        self.btnScreenshot: QPushButton = self.findChild(QPushButton, "btnScreenshot")
        self.lblScreenshotPreview: QLabel = self.findChild(QLabel, "lblScreenshotPreview")

        self.editLaunchTarget: QLineEdit = self.findChild(QLineEdit, "editLaunchTarget")
        self.btnLaunchTarget: QPushButton = self.findChild(QPushButton, "btnLaunchTarget")

        self.btnPowerLock: QPushButton = self.findChild(QPushButton, "btnPowerLock")
        self.btnPowerSleep: QPushButton = self.findChild(QPushButton, "btnPowerSleep")
        self.btnPowerRestart: QPushButton = self.findChild(QPushButton, "btnPowerRestart")
        self.btnPowerShutdown: QPushButton = self.findChild(QPushButton, "btnPowerShutdown")
        self.btnPowerAbort: QPushButton = self.findChild(QPushButton, "btnPowerAbort")

        # Processes & Windows
        self.editProcFilter: QLineEdit = self.findChild(QLineEdit, "editProcFilter")
        self.comboProcSort: QComboBox = self.findChild(QComboBox, "comboProcSort")
        self.btnRefreshProc: QPushButton = self.findChild(QPushButton, "btnRefreshProc")
        self.btnKillProc: QPushButton = self.findChild(QPushButton, "btnKillProc")
        self.tableProcesses: QTableWidget = self.findChild(QTableWidget, "tableProcesses")
        self.tableProcesses.setColumnCount(5)
        self.tableProcesses.setHorizontalHeaderLabels(["PID", "NAME", "CPU %", "MEM (MB)", "STATUS"])
        self.tableProcesses.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.tableProcesses.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tableProcesses.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tableProcesses.setAlternatingRowColors(True)

        self.btnRefreshWin: QPushButton = self.findChild(QPushButton, "btnRefreshWin")
        self.btnWinFocus: QPushButton = self.findChild(QPushButton, "btnWinFocus")
        self.btnWinMin: QPushButton = self.findChild(QPushButton, "btnWinMin")
        self.btnWinMax: QPushButton = self.findChild(QPushButton, "btnWinMax")
        self.btnWinClose: QPushButton = self.findChild(QPushButton, "btnWinClose")
        self.tableWindows: QTableWidget = self.findChild(QTableWidget, "tableWindows")
        self.tableWindows.setColumnCount(4)
        self.tableWindows.setHorizontalHeaderLabels(["WINDOW TITLE", "SIZE", "MINIMIZED", "ACTIVE"])
        self.tableWindows.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.tableWindows.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tableWindows.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tableWindows.setAlternatingRowColors(True)

        # Terminal & Clipboard
        self.editClipboard: QPlainTextEdit = self.findChild(QPlainTextEdit, "editClipboard")
        self.btnReadClip: QPushButton = self.findChild(QPushButton, "btnReadClip")
        self.btnWriteClip: QPushButton = self.findChild(QPushButton, "btnWriteClip")
        self.btnPresetSys: QPushButton = self.findChild(QPushButton, "btnPresetSys")
        self.btnPresetNet: QPushButton = self.findChild(QPushButton, "btnPresetNet")
        self.btnPresetProc: QPushButton = self.findChild(QPushButton, "btnPresetProc")
        self.btnPresetDisk: QPushButton = self.findChild(QPushButton, "btnPresetDisk")
        self.editShellCmd: QLineEdit = self.findChild(QLineEdit, "editShellCmd")
        self.btnRunShell: QPushButton = self.findChild(QPushButton, "btnRunShell")
        self.txtShellOutput: QPlainTextEdit = self.findChild(QPlainTextEdit, "txtShellOutput")

        # MCP Panel & Event Stream
        self.txtMcpConfig: QPlainTextEdit = self.findChild(QPlainTextEdit, "txtMcpConfig")
        self.btnCopyMcpConfig: QPushButton = self.findChild(QPushButton, "btnCopyMcpConfig")
        self.tableMcpTools: QTableWidget = self.findChild(QTableWidget, "tableMcpTools")
        self.tableMcpTools.setColumnCount(2)
        self.tableMcpTools.setHorizontalHeaderLabels(["FASTMCP TOOL", "INVOCATIONS"])
        self.tableMcpTools.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.tableMcpTools.setEditTriggers(QAbstractItemView.NoEditTriggers)

        self.txtEventLog: QPlainTextEdit = self.findChild(QPlainTextEdit, "txtEventLog")
        self.btnClearLog: QPushButton = self.findChild(QPushButton, "btnClearLog")

        for key, spec in THEMES.items():
            self.comboTheme.addItem(spec.label, key)

    def _mount_responsive_svgs(self) -> None:
        self.svg_views: list[ResponsiveSvgView] = []
        mounts = [
            ("heroSvgLayout", self.data_dir / "hero-banner.svg"),
            ("agentFlowSvgLayout", self.data_dir / "agent-flow.svg"),
            ("telemetryCoreSvgLayout", self.data_dir / "telemetry-core.svg"),
            ("resourceSankeySvgLayout", self.data_dir / "resource-sankey.svg"),
            ("mcpBusSvgLayout", self.data_dir / "mcp-bus.svg"),
        ]
        for layout_name, svg_file in mounts:
            lay = self.findChild(QVBoxLayout, layout_name)
            view = ResponsiveSvgView(svg_file, self.theme.bg_root, self)
            if lay is not None:
                lay.addWidget(view)
            self.svg_views.append(view)
        self.hero_svg, self.agent_svg, self.telemetry_svg, self.sankey_svg, self.mcp_bus_svg = self.svg_views

    def _wire_ui_events(self) -> None:
        self.nav_group.idClicked.connect(self._on_nav_clicked)
        self.btnAckAlert.clicked.connect(lambda: self.alertFrame.setVisible(False))
        self.btnToggleLog.clicked.connect(
            lambda: self.eventDockFrame.setVisible(not self.eventDockFrame.isVisible())
        )
        self.btnClearLog.clicked.connect(self.txtEventLog.clear)
        self.comboTheme.currentIndexChanged.connect(self._on_theme_combo)
        self.editQuickCmd.returnPressed.connect(self._run_quick_command)
        QShortcut(QKeySequence("Ctrl+K"), self).activated.connect(self.editQuickCmd.setFocus)

        self.volSlider.valueChanged.connect(self._on_volume_slider)
        self.btnMute.clicked.connect(self._on_mute_clicked)
        self.btnMediaPrev.clicked.connect(lambda: self._run_media("prev"))
        self.btnMediaPlay.clicked.connect(lambda: self._run_media("play_pause"))
        self.btnMediaNext.clicked.connect(lambda: self._run_media("next"))
        self.btnMediaStop.clicked.connect(lambda: self._run_media("stop"))

        self.brightSlider.valueChanged.connect(self._on_brightness_slider)
        self.btnScreenshot.clicked.connect(self._capture_screenshot)

        app_map = {
            "btnAppNotepad": "notepad",
            "btnAppCalc": "calc",
            "btnAppExplorer": "explorer",
            "btnAppTerminal": "powershell",
            "btnAppTaskMgr": "taskmgr",
            "btnAppSettings": "settings",
            "btnAppEdge": "edge",
            "btnAppChrome": "chrome",
        }
        for obj_name, alias in app_map.items():
            btn = self.findChild(QPushButton, obj_name)
            if btn is not None:
                btn.clicked.connect(lambda _=False, a=alias: self._launch(a))
        self.editLaunchTarget.returnPressed.connect(lambda: self._launch(self.editLaunchTarget.text()))
        self.btnLaunchTarget.clicked.connect(lambda: self._launch(self.editLaunchTarget.text()))

        self.btnPowerLock.clicked.connect(lambda: self._power("lock", confirm=True))
        self.btnPowerSleep.clicked.connect(lambda: self._confirm_power("sleep"))
        self.btnPowerRestart.clicked.connect(lambda: self._confirm_power("restart"))
        self.btnPowerShutdown.clicked.connect(lambda: self._confirm_power("shutdown"))
        self.btnPowerAbort.clicked.connect(lambda: self._power("cancel_shutdown", confirm=True))

        self.editProcFilter.textChanged.connect(self._refresh_processes)
        self.comboProcSort.currentIndexChanged.connect(self._refresh_processes)
        self.btnRefreshProc.clicked.connect(self._refresh_processes)
        self.btnKillProc.clicked.connect(self._kill_selected_process)

        self.btnRefreshWin.clicked.connect(self._refresh_windows)
        self.btnWinFocus.clicked.connect(lambda: self._control_selected_window("focus"))
        self.btnWinMin.clicked.connect(lambda: self._control_selected_window("minimize"))
        self.btnWinMax.clicked.connect(lambda: self._control_selected_window("maximize"))
        self.btnWinClose.clicked.connect(lambda: self._control_selected_window("close"))

        self.btnReadClip.clicked.connect(self._read_clipboard)
        self.btnWriteClip.clicked.connect(self._write_clipboard)
        self.btnPresetSys.clicked.connect(
            lambda: self._run_preset_ps("Get-ComputerInfo | Select CsName, OsName, OsVersion | Format-List")
        )
        self.btnPresetNet.clicked.connect(
            lambda: self._run_preset_ps("Get-NetIPAddress -AddressFamily IPv4 | Select InterfaceAlias, IPAddress")
        )
        self.btnPresetProc.clicked.connect(
            lambda: self._run_preset_ps("Get-Process | Sort-Object CPU -Descending | Select -First 8 Name, Id, CPU")
        )
        self.btnPresetDisk.clicked.connect(
            lambda: self._run_preset_ps("Get-PSDrive -PSProvider FileSystem | Select Name, Used, Free")
        )
        self.editShellCmd.returnPressed.connect(self._run_powershell)
        self.btnRunShell.clicked.connect(self._run_powershell)
        self.btnCopyMcpConfig.clicked.connect(self._copy_mcp_config)

    def _connect_bridge_signals(self) -> None:
        self.bridge.log_event.connect(self._append_log)
        self.bridge.theme_requested.connect(self._apply_theme)
        self.bridge.tab_requested.connect(self._switch_tab)
        self.bridge.alert_requested.connect(self._show_alert)
        self.bridge.volume_synced.connect(self._sync_volume_ui)
        self.bridge.brightness_synced.connect(self._sync_brightness_ui)
        self.bridge.screenshot_captured.connect(self._show_screenshot)
        self.bridge.command_executed.connect(self._show_command_output)
        self.bridge.mcp_call_recorded.connect(self._on_mcp_call)
        self.bridge.processes_refresh_requested.connect(self._refresh_processes)

    def _populate_mcp_panel(self) -> None:
        venv_py = self.base_dir / ".venv" / "Scripts" / "python.exe"
        py_cmd = str(venv_py) if venv_py.exists() else "python"
        cfg = {
            "mcpServers": {
                "nexus-scifi-controller": {
                    "command": py_cmd,
                    "args": [str(self.base_dir / "main.py"), "--stdio"],
                    "cwd": str(self.base_dir),
                }
            }
        }
        self._mcp_config_json = json.dumps(cfg, indent=2)
        self.txtMcpConfig.setPlainText(self._mcp_config_json)
        self._refresh_tools_table()

    def _refresh_tools_table(self) -> None:
        names = [
            "get_dashboard_state",
            "set_hud_theme",
            "switch_hud_tab",
            "send_hud_alert",
            "set_computer_volume",
            "set_computer_mute",
            "media_control",
            "set_screen_brightness",
            "list_running_processes",
            "terminate_process",
            "list_open_windows",
            "control_desktop_window",
            "launch_application",
            "capture_screenshot",
            "read_clipboard",
            "write_clipboard",
            "execute_powershell",
            "system_power_action",
            "launch_dashboard_gui",
        ]
        self.tableMcpTools.setRowCount(len(names))
        for r, name in enumerate(names):
            self.tableMcpTools.setItem(r, 0, QTableWidgetItem(name))
            self.tableMcpTools.setItem(r, 1, QTableWidgetItem(str(self.bridge.tool_counts.get(name, 0))))

    def _on_nav_clicked(self, idx: int) -> None:
        self.mainStack.setCurrentIndex(idx)
        for name, tab_i in self.TAB_INDEX.items():
            if tab_i == idx:
                self.bridge.current_tab = name
                break

    @Slot(str)
    def _apply_theme(self, theme_name: str) -> None:
        if theme_name not in THEMES:
            return
        self.theme = THEMES[theme_name]
        self.bridge.current_theme = theme_name
        if theme_name == "obsidian_neural" and getattr(self, "_embedded_qss", ""):
            self.setStyleSheet(self._embedded_qss)
        else:
            self.setStyleSheet(build_stylesheet(self.theme))
        idx = self.comboTheme.findData(theme_name)
        if idx >= 0 and self.comboTheme.currentIndex() != idx:
            self.comboTheme.blockSignals(True)
            self.comboTheme.setCurrentIndex(idx)
            self.comboTheme.blockSignals(False)
        if self._initial_theme_applied:
            for view in self.svg_views:
                view.reload_svg(self.theme.bg_root)
        self._update_mcp_badge()

    def _on_theme_combo(self, idx: int) -> None:
        key = self.comboTheme.itemData(idx)
        if key:
            self._apply_theme(key)
            self._append_log("HUD", f"Theme switched to {key.upper()}")

    @Slot(str)
    def _switch_tab(self, tab_name: str) -> None:
        idx = self.TAB_ALIASES.get(tab_name.lower().strip())
        if idx is not None:
            self.mainStack.setCurrentIndex(idx)
            self.nav_buttons[idx].setChecked(True)
            self.bridge.current_tab = tab_name

    def _run_quick_command(self) -> None:
        raw = self.editQuickCmd.text().strip().lower()
        self.editQuickCmd.clear()
        if not raw:
            return
        if raw in ("mute", "unmute"):
            self._on_mute_clicked(raw == "mute")
        elif "screen" in raw or "snap" in raw:
            self._capture_screenshot()
        elif raw in self.TAB_ALIASES:
            self._switch_tab(raw)
        elif raw in THEMES:
            self._apply_theme(raw)
        elif raw == "lock":
            self._power("lock", confirm=True)
        else:
            self._launch(raw)

    @Slot(str, str)
    def _show_alert(self, title: str, message: str) -> None:
        self.lblAlertText.setText(f"[{title.upper()}] {message}")
        self.alertFrame.setStyleSheet(
            f"background-color: {self.theme.bg_card}; border: 1px solid {self.theme.accent}; "
            f"border-left: 4px solid {self.theme.emerald}; border-radius: 8px;"
        )
        self.alertFrame.setVisible(True)

    @Slot(str, str)
    def _append_log(self, source: str, message: str) -> None:
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self.txtEventLog.appendPlainText(f"[{ts}] [{source}] {message}")

    @Slot(str, int)
    def _on_mcp_call(self, tool_name: str, total: int) -> None:
        self._last_tool = tool_name
        self._update_mcp_badge()
        self._refresh_tools_table()
        self.lblKpiMcp.setText(f"{total} CALLS")
        self.lblKpiMcpSub.setText(f"LAST: {tool_name.upper()}")
        self.mcp_bus_svg.set_svg_text("mcpCallsNum", f"{total} CALLS")

    def _update_mcp_badge(self) -> None:
        online = self.bridge.mcp_online
        col = self.theme.emerald if online else self.theme.danger
        state = "ONLINE" if online else "OFFLINE"
        txt = f"● FASTMCP :{self.bridge.mcp_port} {state} | {self.bridge.total_mcp_calls}"
        self.lblMcpPill.setText(txt)
        self.lblMcpPill.setStyleSheet(
            f"color: {col}; background-color: {self.theme.bg_card}; border: 1px solid {col}; "
            f"padding: 4px 10px; border-radius: 6px; font-weight: bold;"
        )
        self.lblSideMcp.setText(f"● FASTMCP :{self.bridge.mcp_port} {state}")
        self.lblSideMcp.setStyleSheet(f"color: {col}; font-weight: bold; background: transparent;")

    def _tick_clock(self) -> None:
        self.lblClock.setText(datetime.datetime.now().strftime("%H:%M:%S"))
        self._update_mcp_badge()

    def _refresh_telemetry(self) -> None:
        t = self.controller.get_system_telemetry()
        cpu = t["cpu_percent"]
        ram = t["ram_percent"]
        disk = t["disk_percent"]

        self.lblHostMeta.setText(
            f"HOST: {t['hostname']}  |  OS: {t['os']}  |  IP: {t['local_ip']}  |  UPTIME: {t['uptime']}"
        )
        self.lblSideCpu.setText(f"CPU: {cpu:.1f}%")
        self.barSideCpu.setValue(int(cpu))
        self.lblSideRam.setText(f"RAM: {ram:.1f}%")
        self.barSideRam.setValue(int(ram))
        self.lblSideDisk.setText(f"DISK: {disk:.1f}%")
        self.barSideDisk.setValue(int(disk))

        self.lblKpiCpu.setText(f"{cpu:.1f}%")
        self.lblKpiCpuSub.setText(f"{t['cpu_freq_mhz']:.0f} MHz • {len(t['cpu_cores'])} CORES")
        self.lblKpiRam.setText(f"{t['ram_used_gb']:.1f} / {t['ram_total_gb']:.0f} GB")
        self.lblKpiRamSub.setText(f"RAM {ram:.0f}% • DISK {disk:.0f}%")
        self.lblKpiNet.setText(f"↑{t['net_up_kbps']:.1f}  ↓{t['net_down_kbps']:.1f}")
        self.lblKpiNetSub.setText(f"KB/s • PROCS: {t['process_count']}")
        self.lblKpiMcp.setText(f"{self.bridge.total_mcp_calls} CALLS")
        self.lblKpiMcpSub.setText(f"LAST: {self._last_tool.upper()}")

    def _refresh_hardware_controls(self) -> None:
        audio = self.controller.get_audio_state()
        if audio.get("ok"):
            self._sync_volume_ui(audio["volume"], audio["muted"])
        bright = self.controller.get_brightness()
        if bright.get("ok"):
            self._sync_brightness_ui(bright["brightness"])

    @Slot(int, bool)
    def _sync_volume_ui(self, vol: int, muted: bool) -> None:
        self._syncing = True
        self.volSlider.setValue(vol)
        self.lblVolValue.setText(f"Master Volume: {vol}% {'(MUTED)' if muted else ''}")
        self.btnMute.setChecked(muted)
        self.btnMute.setText("MUTED" if muted else "MUTE")
        self._syncing = False

    @Slot(int)
    def _sync_brightness_ui(self, pct: int) -> None:
        self._syncing = True
        self.brightSlider.setValue(pct)
        self.lblBrightValue.setText(f"Display Luminance: {pct}%")
        self._syncing = False

    def _on_volume_slider(self, val: int) -> None:
        self.lblVolValue.setText(f"Master Volume: {val}%")
        if self._syncing:
            return
        res = self.controller.set_volume(val)
        if res.get("ok"):
            self._append_log("SYS", f"Master volume set to {val}%")

    def _on_mute_clicked(self, checked: bool) -> None:
        if self._syncing:
            return
        res = self.controller.set_mute(checked)
        if res.get("ok"):
            self._sync_volume_ui(res["volume"], res["muted"])
            self._append_log("SYS", f"Audio {'muted' if checked else 'unmuted'}")

    def _run_media(self, action: str) -> None:
        res = self.controller.media_control(action)
        self._append_log("SYS" if res.get("ok") else "ERROR", f"Media {action}: {res}")

    def _on_brightness_slider(self, val: int) -> None:
        self.lblBrightValue.setText(f"Display Luminance: {val}%")
        if self._syncing:
            return
        res = self.controller.set_brightness(val)
        if res.get("ok"):
            self._append_log("SYS", f"Brightness set to {val}%")

    def _capture_screenshot(self) -> None:
        res = self.controller.take_screenshot()
        if res.get("ok"):
            self._show_screenshot(res["path"])
            self._append_log("SYS", f"Screenshot saved: {res['path']}")
        else:
            self._append_log("ERROR", f"Screenshot failed: {res.get('error')}")

    @Slot(str)
    def _show_screenshot(self, path: str) -> None:
        pix = QPixmap(path)
        if not pix.isNull():
            scaled = pix.scaled(
                max(260, self.lblScreenshotPreview.width() - 10),
                110,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation,
            )
            self.lblScreenshotPreview.setPixmap(scaled)

    def _launch(self, target: str) -> None:
        res = self.controller.launch_app(target)
        self._append_log("SYS" if res.get("ok") else "ERROR", f"Launch '{target}': {res}")

    def _power(self, action: str, confirm: bool = False) -> None:
        res = self.controller.power_action(action, confirm=confirm)
        self._append_log("SYS" if res.get("ok") else "ERROR", f"Power {action}: {res}")

    def _confirm_power(self, action: str) -> None:
        reply = QMessageBox.warning(
            self,
            "CONFIRM POWER PROTOCOL",
            f"Execute system '{action.upper()}' now?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            self._power(action, confirm=True)

    @Slot()
    def _refresh_processes(self) -> None:
        procs = self.controller.list_processes(
            limit=40,
            sort_by=self.comboProcSort.currentText(),
            filter_text=self.editProcFilter.text(),
        )
        self.tableProcesses.setRowCount(len(procs))
        for r, p in enumerate(procs):
            self.tableProcesses.setItem(r, 0, QTableWidgetItem(str(p["pid"])))
            self.tableProcesses.setItem(r, 1, QTableWidgetItem(p["name"]))
            self.tableProcesses.setItem(r, 2, QTableWidgetItem(f"{p['cpu']:.1f}"))
            self.tableProcesses.setItem(r, 3, QTableWidgetItem(f"{p['memory_mb']:.1f}"))
            self.tableProcesses.setItem(r, 4, QTableWidgetItem(p["status"]))

    def _kill_selected_process(self) -> None:
        row = self.tableProcesses.currentRow()
        if row < 0:
            return
        pid = int(self.tableProcesses.item(row, 0).text())
        name = self.tableProcesses.item(row, 1).text()
        reply = QMessageBox.warning(
            self,
            "TERMINATE PROCESS",
            f"Terminate {name} (PID {pid})?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            res = self.controller.kill_process(pid)
            self._append_log("SYS" if res.get("ok") else "ERROR", f"Kill PID {pid}: {res}")
            self._refresh_processes()

    def _refresh_windows(self) -> None:
        wins = self.controller.list_windows()
        self.tableWindows.setRowCount(len(wins))
        for r, w in enumerate(wins):
            self.tableWindows.setItem(r, 0, QTableWidgetItem(w["title"]))
            self.tableWindows.setItem(r, 1, QTableWidgetItem(f"{w['width']}x{w['height']}"))
            self.tableWindows.setItem(r, 2, QTableWidgetItem("YES" if w["minimized"] else "NO"))
            self.tableWindows.setItem(r, 3, QTableWidgetItem("ACTIVE" if w["active"] else "-"))

    def _control_selected_window(self, action: str) -> None:
        row = self.tableWindows.currentRow()
        if row < 0:
            return
        title = self.tableWindows.item(row, 0).text()
        res = self.controller.control_window(title, action)
        self._append_log("SYS" if res.get("ok") else "ERROR", f"Window {action}: {res}")
        self._refresh_windows()

    def _read_clipboard(self) -> None:
        res = self.controller.get_clipboard()
        if res.get("ok"):
            self.editClipboard.setPlainText(res["text"])
            self._append_log("SYS", f"Read {res['length']} chars from clipboard")

    def _write_clipboard(self) -> None:
        res = self.controller.set_clipboard(self.editClipboard.toPlainText())
        if res.get("ok"):
            self._append_log("SYS", f"Copied {res['length']} chars to clipboard")

    def _run_preset_ps(self, cmd: str) -> None:
        self.editShellCmd.setText(cmd)
        self._run_powershell()

    def _run_powershell(self) -> None:
        cmd = self.editShellCmd.text().strip()
        if not cmd:
            return
        res = self.controller.run_shell_command(cmd)
        out = res.get("stdout") or res.get("stderr") or res.get("error") or "(no output)"
        self._show_command_output(cmd, out)
        self._append_log("SHELL", cmd)

    @Slot(str, str)
    def _show_command_output(self, cmd: str, output: str) -> None:
        self.txtShellOutput.appendPlainText(f"> {cmd}\n{output}\n")

    def _copy_mcp_config(self) -> None:
        self.controller.set_clipboard(self._mcp_config_json)
        self._show_alert("CLIPBOARD", "Antigravity MCP config JSON copied to clipboard.")
        self._append_log("HUD", "Copied Antigravity MCP config JSON")

    def closeEvent(self, event) -> None:
        if self.mcp_server is not None:
            self.mcp_server.stop()
        super().closeEvent(event)
