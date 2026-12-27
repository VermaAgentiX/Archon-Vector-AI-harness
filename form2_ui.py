# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'form2.ui'
##
## Created by: Qt User Interface Compiler version 6.12.1
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QComboBox, QFrame, QGridLayout,
    QHBoxLayout, QHeaderView, QLabel, QLineEdit,
    QMainWindow, QPlainTextEdit, QProgressBar, QPushButton,
    QScrollArea, QSizePolicy, QSlider, QSpacerItem,
    QSplitter, QStackedWidget, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QWidget)




class Ui_NexusWindow(object):
    def setupUi(self, NexusWindow):
        if not NexusWindow.objectName():
            NexusWindow.setObjectName(u"NexusWindow")
        NexusWindow.resize(1440, 900)
        NexusWindow.setStyleSheet(u"/* NEXUS-OS Figma Obsidian Neural Design System */\n"
"QMainWindow, QWidget#centralwidget, QWidget#scrollCommandContents, QWidget#scrollTopologyContents,\n"
"QWidget#pageCommand, QWidget#pageTopology, QWidget#pageProcesses, QWidget#pageMcpTerminal {\n"
"    background-color: #050608;\n"
"    color: #F1F5F9;\n"
"    font-family: \"JetBrains Mono\", \"Cascadia Mono\", \"Consolas\", \"Segoe UI\", monospace;\n"
"    font-size: 11px;\n"
"}\n"
"\n"
"QScrollArea {\n"
"    background-color: transparent;\n"
"    border: none;\n"
"}\n"
"\n"
"/* Panels: Sidebar, TopBar, EventDock */\n"
"QFrame#sidebarFrame, QFrame#topBarFrame, QFrame#eventDockFrame {\n"
"    background-color: #080B11;\n"
"    border: 1px solid #1B2433;\n"
"    border-radius: 10px;\n"
"}\n"
"\n"
"/* Cards */\n"
"QFrame#kpiCard1, QFrame#kpiCard2, QFrame#kpiCard3, QFrame#kpiCard4,\n"
"QFrame#cardAudio, QFrame#cardDisplay, QFrame#cardLauncher, QFrame#cardPower,\n"
"QFrame#cardProcessMatrix, QFrame#cardWindowOrch, QFrame#cardMcpCfg,\n"
"QFrame#cardShell, QFra"
                        "me#cardClipboard, QFrame#alertFrame {\n"
"    background-color: #0C111A;\n"
"    border: 1px solid #1B2433;\n"
"    border-radius: 10px;\n"
"}\n"
"\n"
"/* SVG Containers */\n"
"QFrame#heroSvgContainer, QFrame#agentFlowSvgContainer,\n"
"QFrame#telemetryCoreSvgContainer, QFrame#resourceSankeySvgContainer,\n"
"QFrame#mcpBusSvgContainer {\n"
"    background-color: #050608;\n"
"    border: 1px solid #1B2433;\n"
"    border-radius: 12px;\n"
"}\n"
"\n"
"/* Typography */\n"
"QLabel#lblBrandTitle {\n"
"    font-family: \"Space Grotesk\", \"Segoe UI\", sans-serif;\n"
"    font-size: 16px;\n"
"    font-weight: bold;\n"
"    color: #F1F5F9;\n"
"    letter-spacing: 1px;\n"
"    background: transparent;\n"
"}\n"
"QLabel#lblBrandSub, QLabel#lblHostMeta, QLabel#lblKpiCpuSub,\n"
"QLabel#lblKpiRamSub, QLabel#lblKpiNetSub, QLabel#lblKpiMcpSub,\n"
"QLabel#lblSideCpu, QLabel#lblSideRam, QLabel#lblSideDisk, QLabel#lblMcpEndpoints {\n"
"    color: #7A899E;\n"
"    font-size: 10px;\n"
"    background: transparent;\n"
"}\n"
"QLabel#lb"
                        "lStatusOnline {\n"
"    color: #10F5A0;\n"
"    font-size: 12.5px;\n"
"    font-weight: bold;\n"
"    letter-spacing: 1px;\n"
"    background: transparent;\n"
"}\n"
"QLabel#lblClock {\n"
"    color: #F1F5F9;\n"
"    font-size: 12px;\n"
"    font-weight: bold;\n"
"    background: transparent;\n"
"}\n"
"QLabel#lblNavWorkspace, QLabel#lblSideTelemetry, QLabel#lblKpi1Head,\n"
"QLabel#lblAudioTag, QLabel#lblOpticsTag, QLabel#lblProcHeader, QLabel#lblEventStream {\n"
"    color: #58A6FF;\n"
"    font-size: 9.5px;\n"
"    font-weight: bold;\n"
"    letter-spacing: 1.4px;\n"
"    background: transparent;\n"
"}\n"
"QLabel#lblKpi2Head, QLabel#lblLaunchTag, QLabel#lblMcpHeader {\n"
"    color: #10F5A0;\n"
"    font-size: 9.5px;\n"
"    font-weight: bold;\n"
"    letter-spacing: 1.4px;\n"
"    background: transparent;\n"
"}\n"
"QLabel#lblKpi3Head, QLabel#lblWinHeader, QLabel#lblClipHeader {\n"
"    color: #8B7CFF;\n"
"    font-size: 9.5px;\n"
"    font-weight: bold;\n"
"    letter-spacing: 1.4px;\n"
"    background: trans"
                        "parent;\n"
"}\n"
"QLabel#lblKpi4Head, QLabel#lblPowerTag, QLabel#lblShellHeader {\n"
"    color: #FFB454;\n"
"    font-size: 9.5px;\n"
"    font-weight: bold;\n"
"    letter-spacing: 1.4px;\n"
"    background: transparent;\n"
"}\n"
"QLabel#lblKpiCpu, QLabel#lblKpiRam, QLabel#lblKpiNet, QLabel#lblKpiMcp {\n"
"    font-family: \"Inter\", \"Segoe UI\", sans-serif;\n"
"    font-size: 18px;\n"
"    font-weight: bold;\n"
"    color: #F1F5F9;\n"
"    background: transparent;\n"
"}\n"
"QLabel#lblVolValue, QLabel#lblBrightValue {\n"
"    font-family: \"Inter\", \"Segoe UI\", sans-serif;\n"
"    font-size: 12px;\n"
"    font-weight: bold;\n"
"    color: #F1F5F9;\n"
"    background: transparent;\n"
"}\n"
"QLabel#lblSideMcp {\n"
"    color: #10F5A0;\n"
"    font-size: 10.5px;\n"
"    font-weight: bold;\n"
"    background: transparent;\n"
"}\n"
"QLabel#lblMcpPill {\n"
"    color: #10F5A0;\n"
"    background-color: #0C111A;\n"
"    border: 1px solid #10F5A0;\n"
"    border-radius: 7px;\n"
"    padding: 5px 12px;\n"
"    fon"
                        "t-size: 10px;\n"
"    font-weight: bold;\n"
"}\n"
"QLabel#lblScreenshotPreview {\n"
"    background-color: #050608;\n"
"    border: 1px solid #1B2433;\n"
"    border-radius: 6px;\n"
"    color: #7A899E;\n"
"    font-size: 9.5px;\n"
"}\n"
"\n"
"/* Buttons */\n"
"QPushButton {\n"
"    background-color: #080B11;\n"
"    color: #F1F5F9;\n"
"    border: 1px solid #1B2433;\n"
"    border-radius: 7px;\n"
"    padding: 6px 12px;\n"
"    font-size: 10px;\n"
"    font-weight: bold;\n"
"}\n"
"QPushButton:hover {\n"
"    border: 1px solid #58A6FF;\n"
"    color: #58A6FF;\n"
"    background-color: #0C111A;\n"
"}\n"
"QPushButton:pressed {\n"
"    background-color: #58A6FF;\n"
"    color: #050608;\n"
"}\n"
"\n"
"/* Sidebar Navigation Pills */\n"
"QPushButton#btnNavCommand, QPushButton#btnNavTopology,\n"
"QPushButton#btnNavProcesses, QPushButton#btnNavMcp {\n"
"    text-align: left;\n"
"    padding: 9px 12px;\n"
"    border-radius: 8px;\n"
"    border: 1px solid transparent;\n"
"    background-color: transparent;\n"
"    colo"
                        "r: #7A899E;\n"
"    font-size: 11px;\n"
"}\n"
"QPushButton#btnNavCommand:hover, QPushButton#btnNavTopology:hover,\n"
"QPushButton#btnNavProcesses:hover, QPushButton#btnNavMcp:hover {\n"
"    background-color: #0C111A;\n"
"    color: #F1F5F9;\n"
"    border: 1px solid #1B2433;\n"
"}\n"
"QPushButton#btnNavCommand:checked, QPushButton#btnNavTopology:checked,\n"
"QPushButton#btnNavProcesses:checked, QPushButton#btnNavMcp:checked {\n"
"    background-color: #0C111A;\n"
"    color: #10F5A0;\n"
"    border: 1px solid #10F5A0;\n"
"}\n"
"\n"
"/* Cyan Action Buttons */\n"
"QPushButton#btnScreenshot, QPushButton#btnLaunchTarget, QPushButton#btnPowerLock,\n"
"QPushButton#btnWinFocus, QPushButton#btnCopyMcpConfig, QPushButton#btnRunShell,\n"
"QPushButton#btnWriteClip {\n"
"    border: 1px solid #58A6FF;\n"
"    color: #58A6FF;\n"
"}\n"
"QPushButton#btnScreenshot:hover, QPushButton#btnLaunchTarget:hover, QPushButton#btnPowerLock:hover,\n"
"QPushButton#btnWinFocus:hover, QPushButton#btnCopyMcpConfig:hover, QPushButton#btnRun"
                        "Shell:hover,\n"
"QPushButton#btnWriteClip:hover {\n"
"    background-color: #58A6FF;\n"
"    color: #050608;\n"
"}\n"
"\n"
"/* Crimson Danger Buttons */\n"
"QPushButton#btnPowerRestart, QPushButton#btnPowerShutdown,\n"
"QPushButton#btnKillProc, QPushButton#btnWinClose {\n"
"    border: 1px solid #F43F5E;\n"
"    color: #F43F5E;\n"
"}\n"
"QPushButton#btnPowerRestart:hover, QPushButton#btnPowerShutdown:hover,\n"
"QPushButton#btnKillProc:hover, QPushButton#btnWinClose:hover {\n"
"    background-color: #F43F5E;\n"
"    color: #FFFFFF;\n"
"}\n"
"\n"
"/* Mute Active Toggle */\n"
"QPushButton#btnMute:checked {\n"
"    background-color: #10F5A0;\n"
"    color: #050608;\n"
"    border: 1px solid #10F5A0;\n"
"}\n"
"\n"
"/* Sliders */\n"
"QSlider::groove:horizontal {\n"
"    height: 6px;\n"
"    background: #050608;\n"
"    border: 1px solid #1B2433;\n"
"    border-radius: 3px;\n"
"}\n"
"QSlider#volSlider::sub-page:horizontal {\n"
"    background: #10F5A0;\n"
"    border-radius: 3px;\n"
"}\n"
"QSlider#brightSlider::sub-p"
                        "age:horizontal {\n"
"    background: #58A6FF;\n"
"    border-radius: 3px;\n"
"}\n"
"QSlider::handle:horizontal {\n"
"    background: #F1F5F9;\n"
"    border: 2px solid #58A6FF;\n"
"    width: 14px;\n"
"    margin: -5px 0;\n"
"    border-radius: 7px;\n"
"}\n"
"\n"
"/* Sidebar Telemetry Progress Bars */\n"
"QProgressBar {\n"
"    background-color: #050608;\n"
"    border: 1px solid #1B2433;\n"
"    border-radius: 3px;\n"
"    height: 6px;\n"
"}\n"
"QProgressBar#barSideCpu::chunk { background-color: #10F5A0; border-radius: 3px; }\n"
"QProgressBar#barSideRam::chunk { background-color: #58A6FF; border-radius: 3px; }\n"
"QProgressBar#barSideDisk::chunk { background-color: #8B7CFF; border-radius: 3px; }\n"
"\n"
"/* Inputs and Tables */\n"
"QLineEdit, QPlainTextEdit, QComboBox {\n"
"    background-color: #050608;\n"
"    color: #F1F5F9;\n"
"    border: 1px solid #1B2433;\n"
"    border-radius: 6px;\n"
"    padding: 6px 10px;\n"
"    font-size: 10px;\n"
"}\n"
"QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus {\n"
""
                        "    border: 1px solid #58A6FF;\n"
"}\n"
"QPlainTextEdit#txtShellOutput {\n"
"    color: #10F5A0;\n"
"}\n"
"QTableWidget {\n"
"    background-color: #050608;\n"
"    alternate-background-color: #0C111A;\n"
"    gridline-color: #1B2433;\n"
"    border: 1px solid #1B2433;\n"
"    border-radius: 6px;\n"
"    color: #F1F5F9;\n"
"}\n"
"QHeaderView::section {\n"
"    background-color: #080B11;\n"
"    color: #58A6FF;\n"
"    border: 1px solid #1B2433;\n"
"    padding: 6px;\n"
"    font-size: 10px;\n"
"    font-weight: bold;\n"
"}\n"
"QScrollBar:vertical {\n"
"    background: #050608;\n"
"    width: 6px;\n"
"}\n"
"QScrollBar::handle:vertical {\n"
"    background: #1B2433;\n"
"    border-radius: 3px;\n"
"    min-height: 24px;\n"
"}")
        self.centralwidget = QWidget(NexusWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.rootLayout = QHBoxLayout(self.centralwidget)
        self.rootLayout.setSpacing(12)
        self.rootLayout.setObjectName(u"rootLayout")
        self.rootLayout.setContentsMargins(10, 10, 10, 10)
        self.sidebarFrame = QFrame(self.centralwidget)
        self.sidebarFrame.setObjectName(u"sidebarFrame")
        self.sidebarFrame.setMinimumSize(QSize(220, 0))
        self.sidebarFrame.setMaximumSize(QSize(220, 16777215))
        self.sidebarFrame.setFrameShape(QFrame.StyledPanel)
        self.sidebarLayout = QVBoxLayout(self.sidebarFrame)
        self.sidebarLayout.setSpacing(8)
        self.sidebarLayout.setObjectName(u"sidebarLayout")
        self.sidebarLayout.setContentsMargins(14, 16, 14, 14)
        self.lblBrandTitle = QLabel(self.sidebarFrame)
        self.lblBrandTitle.setObjectName(u"lblBrandTitle")

        self.sidebarLayout.addWidget(self.lblBrandTitle)

        self.lblBrandSub = QLabel(self.sidebarFrame)
        self.lblBrandSub.setObjectName(u"lblBrandSub")

        self.sidebarLayout.addWidget(self.lblBrandSub)

        self.lblNavWorkspace = QLabel(self.sidebarFrame)
        self.lblNavWorkspace.setObjectName(u"lblNavWorkspace")

        self.sidebarLayout.addWidget(self.lblNavWorkspace)

        self.btnNavCommand = QPushButton(self.sidebarFrame)
        self.btnNavCommand.setObjectName(u"btnNavCommand")
        self.btnNavCommand.setCheckable(True)
        self.btnNavCommand.setChecked(True)

        self.sidebarLayout.addWidget(self.btnNavCommand)

        self.btnNavTopology = QPushButton(self.sidebarFrame)
        self.btnNavTopology.setObjectName(u"btnNavTopology")
        self.btnNavTopology.setCheckable(True)

        self.sidebarLayout.addWidget(self.btnNavTopology)

        self.btnNavProcesses = QPushButton(self.sidebarFrame)
        self.btnNavProcesses.setObjectName(u"btnNavProcesses")
        self.btnNavProcesses.setCheckable(True)

        self.sidebarLayout.addWidget(self.btnNavProcesses)

        self.btnNavMcp = QPushButton(self.sidebarFrame)
        self.btnNavMcp.setObjectName(u"btnNavMcp")
        self.btnNavMcp.setCheckable(True)

        self.sidebarLayout.addWidget(self.btnNavMcp)

        self.sidebarSpacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.sidebarLayout.addItem(self.sidebarSpacer)

        self.lblSideTelemetry = QLabel(self.sidebarFrame)
        self.lblSideTelemetry.setObjectName(u"lblSideTelemetry")

        self.sidebarLayout.addWidget(self.lblSideTelemetry)

        self.lblSideCpu = QLabel(self.sidebarFrame)
        self.lblSideCpu.setObjectName(u"lblSideCpu")

        self.sidebarLayout.addWidget(self.lblSideCpu)

        self.barSideCpu = QProgressBar(self.sidebarFrame)
        self.barSideCpu.setObjectName(u"barSideCpu")
        self.barSideCpu.setValue(22)
        self.barSideCpu.setTextVisible(False)

        self.sidebarLayout.addWidget(self.barSideCpu)

        self.lblSideRam = QLabel(self.sidebarFrame)
        self.lblSideRam.setObjectName(u"lblSideRam")

        self.sidebarLayout.addWidget(self.lblSideRam)

        self.barSideRam = QProgressBar(self.sidebarFrame)
        self.barSideRam.setObjectName(u"barSideRam")
        self.barSideRam.setValue(42)
        self.barSideRam.setTextVisible(False)

        self.sidebarLayout.addWidget(self.barSideRam)

        self.lblSideDisk = QLabel(self.sidebarFrame)
        self.lblSideDisk.setObjectName(u"lblSideDisk")

        self.sidebarLayout.addWidget(self.lblSideDisk)

        self.barSideDisk = QProgressBar(self.sidebarFrame)
        self.barSideDisk.setObjectName(u"barSideDisk")
        self.barSideDisk.setValue(51)
        self.barSideDisk.setTextVisible(False)

        self.sidebarLayout.addWidget(self.barSideDisk)

        self.lblSideMcp = QLabel(self.sidebarFrame)
        self.lblSideMcp.setObjectName(u"lblSideMcp")

        self.sidebarLayout.addWidget(self.lblSideMcp)


        self.rootLayout.addWidget(self.sidebarFrame)

        self.workspaceCol = QVBoxLayout()
        self.workspaceCol.setSpacing(10)
        self.workspaceCol.setObjectName(u"workspaceCol")
        self.topBarFrame = QFrame(self.centralwidget)
        self.topBarFrame.setObjectName(u"topBarFrame")
        self.topBarFrame.setMinimumSize(QSize(0, 56))
        self.topBarFrame.setMaximumSize(QSize(16777215, 56))
        self.topBarFrame.setFrameShape(QFrame.StyledPanel)
        self.topBarLayout = QHBoxLayout(self.topBarFrame)
        self.topBarLayout.setSpacing(10)
        self.topBarLayout.setObjectName(u"topBarLayout")
        self.topBarLayout.setContentsMargins(14, 8, 14, 8)
        self.topTitleCol = QVBoxLayout()
        self.topTitleCol.setSpacing(2)
        self.topTitleCol.setObjectName(u"topTitleCol")
        self.lblStatusOnline = QLabel(self.topBarFrame)
        self.lblStatusOnline.setObjectName(u"lblStatusOnline")

        self.topTitleCol.addWidget(self.lblStatusOnline)

        self.lblHostMeta = QLabel(self.topBarFrame)
        self.lblHostMeta.setObjectName(u"lblHostMeta")

        self.topTitleCol.addWidget(self.lblHostMeta)


        self.topBarLayout.addLayout(self.topTitleCol)

        self.topSpacer = QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.topBarLayout.addItem(self.topSpacer)

        self.editQuickCmd = QLineEdit(self.topBarFrame)
        self.editQuickCmd.setObjectName(u"editQuickCmd")
        self.editQuickCmd.setMinimumSize(QSize(260, 32))

        self.topBarLayout.addWidget(self.editQuickCmd)

        self.lblMcpPill = QLabel(self.topBarFrame)
        self.lblMcpPill.setObjectName(u"lblMcpPill")

        self.topBarLayout.addWidget(self.lblMcpPill)

        self.lblClock = QLabel(self.topBarFrame)
        self.lblClock.setObjectName(u"lblClock")

        self.topBarLayout.addWidget(self.lblClock)

        self.comboTheme = QComboBox(self.topBarFrame)
        self.comboTheme.setObjectName(u"comboTheme")
        self.comboTheme.setMinimumSize(QSize(140, 32))

        self.topBarLayout.addWidget(self.comboTheme)

        self.btnToggleLog = QPushButton(self.topBarFrame)
        self.btnToggleLog.setObjectName(u"btnToggleLog")

        self.topBarLayout.addWidget(self.btnToggleLog)


        self.workspaceCol.addWidget(self.topBarFrame)

        self.alertFrame = QFrame(self.centralwidget)
        self.alertFrame.setObjectName(u"alertFrame")
        self.alertFrame.setFrameShape(QFrame.StyledPanel)
        self.alertLayout = QHBoxLayout(self.alertFrame)
        self.alertLayout.setObjectName(u"alertLayout")
        self.alertLayout.setContentsMargins(12, 6, 12, 6)
        self.lblAlertText = QLabel(self.alertFrame)
        self.lblAlertText.setObjectName(u"lblAlertText")

        self.alertLayout.addWidget(self.lblAlertText)

        self.alertSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.alertLayout.addItem(self.alertSpacer)

        self.btnAckAlert = QPushButton(self.alertFrame)
        self.btnAckAlert.setObjectName(u"btnAckAlert")

        self.alertLayout.addWidget(self.btnAckAlert)


        self.workspaceCol.addWidget(self.alertFrame)

        self.centerSplitter = QSplitter(self.centralwidget)
        self.centerSplitter.setObjectName(u"centerSplitter")
        self.centerSplitter.setOrientation(Qt.Horizontal)
        self.mainStack = QStackedWidget(self.centerSplitter)
        self.mainStack.setObjectName(u"mainStack")
        self.pageCommand = QWidget()
        self.pageCommand.setObjectName(u"pageCommand")
        self.pageCommandLayout = QVBoxLayout(self.pageCommand)
        self.pageCommandLayout.setObjectName(u"pageCommandLayout")
        self.pageCommandLayout.setContentsMargins(0, 0, 0, 0)
        self.scrollCommand = QScrollArea(self.pageCommand)
        self.scrollCommand.setObjectName(u"scrollCommand")
        self.scrollCommand.setWidgetResizable(True)
        self.scrollCommandContents = QWidget()
        self.scrollCommandContents.setObjectName(u"scrollCommandContents")
        self.commandInnerLayout = QVBoxLayout(self.scrollCommandContents)
        self.commandInnerLayout.setSpacing(10)
        self.commandInnerLayout.setObjectName(u"commandInnerLayout")
        self.commandInnerLayout.setContentsMargins(2, 2, 2, 2)
        self.heroSvgContainer = QFrame(self.scrollCommandContents)
        self.heroSvgContainer.setObjectName(u"heroSvgContainer")
        self.heroSvgContainer.setMinimumSize(QSize(0, 250))
        self.heroSvgContainer.setFrameShape(QFrame.StyledPanel)
        self.heroSvgLayout = QVBoxLayout(self.heroSvgContainer)
        self.heroSvgLayout.setObjectName(u"heroSvgLayout")
        self.heroSvgLayout.setContentsMargins(2, 2, 2, 2)

        self.commandInnerLayout.addWidget(self.heroSvgContainer)

        self.kpiRowLayout = QHBoxLayout()
        self.kpiRowLayout.setSpacing(10)
        self.kpiRowLayout.setObjectName(u"kpiRowLayout")
        self.kpiCard1 = QFrame(self.scrollCommandContents)
        self.kpiCard1.setObjectName(u"kpiCard1")
        self.kpiCard1.setFrameShape(QFrame.StyledPanel)
        self.kpi1Lay = QVBoxLayout(self.kpiCard1)
        self.kpi1Lay.setSpacing(4)
        self.kpi1Lay.setObjectName(u"kpi1Lay")
        self.kpi1Lay.setContentsMargins(12, 10, 12, 10)
        self.lblKpi1Head = QLabel(self.kpiCard1)
        self.lblKpi1Head.setObjectName(u"lblKpi1Head")

        self.kpi1Lay.addWidget(self.lblKpi1Head)

        self.lblKpiCpu = QLabel(self.kpiCard1)
        self.lblKpiCpu.setObjectName(u"lblKpiCpu")

        self.kpi1Lay.addWidget(self.lblKpiCpu)

        self.lblKpiCpuSub = QLabel(self.kpiCard1)
        self.lblKpiCpuSub.setObjectName(u"lblKpiCpuSub")

        self.kpi1Lay.addWidget(self.lblKpiCpuSub)


        self.kpiRowLayout.addWidget(self.kpiCard1)

        self.kpiCard2 = QFrame(self.scrollCommandContents)
        self.kpiCard2.setObjectName(u"kpiCard2")
        self.kpiCard2.setFrameShape(QFrame.StyledPanel)
        self.kpi2Lay = QVBoxLayout(self.kpiCard2)
        self.kpi2Lay.setSpacing(4)
        self.kpi2Lay.setObjectName(u"kpi2Lay")
        self.kpi2Lay.setContentsMargins(12, 10, 12, 10)
        self.lblKpi2Head = QLabel(self.kpiCard2)
        self.lblKpi2Head.setObjectName(u"lblKpi2Head")

        self.kpi2Lay.addWidget(self.lblKpi2Head)

        self.lblKpiRam = QLabel(self.kpiCard2)
        self.lblKpiRam.setObjectName(u"lblKpiRam")

        self.kpi2Lay.addWidget(self.lblKpiRam)

        self.lblKpiRamSub = QLabel(self.kpiCard2)
        self.lblKpiRamSub.setObjectName(u"lblKpiRamSub")

        self.kpi2Lay.addWidget(self.lblKpiRamSub)


        self.kpiRowLayout.addWidget(self.kpiCard2)

        self.kpiCard3 = QFrame(self.scrollCommandContents)
        self.kpiCard3.setObjectName(u"kpiCard3")
        self.kpiCard3.setFrameShape(QFrame.StyledPanel)
        self.kpi3Lay = QVBoxLayout(self.kpiCard3)
        self.kpi3Lay.setSpacing(4)
        self.kpi3Lay.setObjectName(u"kpi3Lay")
        self.kpi3Lay.setContentsMargins(12, 10, 12, 10)
        self.lblKpi3Head = QLabel(self.kpiCard3)
        self.lblKpi3Head.setObjectName(u"lblKpi3Head")

        self.kpi3Lay.addWidget(self.lblKpi3Head)

        self.lblKpiNet = QLabel(self.kpiCard3)
        self.lblKpiNet.setObjectName(u"lblKpiNet")

        self.kpi3Lay.addWidget(self.lblKpiNet)

        self.lblKpiNetSub = QLabel(self.kpiCard3)
        self.lblKpiNetSub.setObjectName(u"lblKpiNetSub")

        self.kpi3Lay.addWidget(self.lblKpiNetSub)


        self.kpiRowLayout.addWidget(self.kpiCard3)

        self.kpiCard4 = QFrame(self.scrollCommandContents)
        self.kpiCard4.setObjectName(u"kpiCard4")
        self.kpiCard4.setFrameShape(QFrame.StyledPanel)
        self.kpi4Lay = QVBoxLayout(self.kpiCard4)
        self.kpi4Lay.setSpacing(4)
        self.kpi4Lay.setObjectName(u"kpi4Lay")
        self.kpi4Lay.setContentsMargins(12, 10, 12, 10)
        self.lblKpi4Head = QLabel(self.kpiCard4)
        self.lblKpi4Head.setObjectName(u"lblKpi4Head")

        self.kpi4Lay.addWidget(self.lblKpi4Head)

        self.lblKpiMcp = QLabel(self.kpiCard4)
        self.lblKpiMcp.setObjectName(u"lblKpiMcp")

        self.kpi4Lay.addWidget(self.lblKpiMcp)

        self.lblKpiMcpSub = QLabel(self.kpiCard4)
        self.lblKpiMcpSub.setObjectName(u"lblKpiMcpSub")

        self.kpi4Lay.addWidget(self.lblKpiMcpSub)


        self.kpiRowLayout.addWidget(self.kpiCard4)


        self.commandInnerLayout.addLayout(self.kpiRowLayout)

        self.controlNodesGrid = QGridLayout()
        self.controlNodesGrid.setSpacing(10)
        self.controlNodesGrid.setObjectName(u"controlNodesGrid")
        self.cardAudio = QFrame(self.scrollCommandContents)
        self.cardAudio.setObjectName(u"cardAudio")
        self.cardAudio.setFrameShape(QFrame.StyledPanel)
        self.audioCardLay = QVBoxLayout(self.cardAudio)
        self.audioCardLay.setSpacing(8)
        self.audioCardLay.setObjectName(u"audioCardLay")
        self.audioCardLay.setContentsMargins(14, 12, 14, 12)
        self.lblAudioTag = QLabel(self.cardAudio)
        self.lblAudioTag.setObjectName(u"lblAudioTag")

        self.audioCardLay.addWidget(self.lblAudioTag)

        self.lblVolValue = QLabel(self.cardAudio)
        self.lblVolValue.setObjectName(u"lblVolValue")

        self.audioCardLay.addWidget(self.lblVolValue)

        self.volSliderRow = QHBoxLayout()
        self.volSliderRow.setObjectName(u"volSliderRow")
        self.volSlider = QSlider(self.cardAudio)
        self.volSlider.setObjectName(u"volSlider")
        self.volSlider.setMaximum(100)
        self.volSlider.setValue(68)
        self.volSlider.setOrientation(Qt.Horizontal)

        self.volSliderRow.addWidget(self.volSlider)

        self.btnMute = QPushButton(self.cardAudio)
        self.btnMute.setObjectName(u"btnMute")
        self.btnMute.setCheckable(True)

        self.volSliderRow.addWidget(self.btnMute)


        self.audioCardLay.addLayout(self.volSliderRow)

        self.mediaBtnRow = QHBoxLayout()
        self.mediaBtnRow.setObjectName(u"mediaBtnRow")
        self.btnMediaPrev = QPushButton(self.cardAudio)
        self.btnMediaPrev.setObjectName(u"btnMediaPrev")

        self.mediaBtnRow.addWidget(self.btnMediaPrev)

        self.btnMediaPlay = QPushButton(self.cardAudio)
        self.btnMediaPlay.setObjectName(u"btnMediaPlay")

        self.mediaBtnRow.addWidget(self.btnMediaPlay)

        self.btnMediaNext = QPushButton(self.cardAudio)
        self.btnMediaNext.setObjectName(u"btnMediaNext")

        self.mediaBtnRow.addWidget(self.btnMediaNext)

        self.btnMediaStop = QPushButton(self.cardAudio)
        self.btnMediaStop.setObjectName(u"btnMediaStop")

        self.mediaBtnRow.addWidget(self.btnMediaStop)


        self.audioCardLay.addLayout(self.mediaBtnRow)


        self.controlNodesGrid.addWidget(self.cardAudio, 0, 0, 1, 1)

        self.cardDisplay = QFrame(self.scrollCommandContents)
        self.cardDisplay.setObjectName(u"cardDisplay")
        self.cardDisplay.setFrameShape(QFrame.StyledPanel)
        self.displayCardLay = QVBoxLayout(self.cardDisplay)
        self.displayCardLay.setSpacing(8)
        self.displayCardLay.setObjectName(u"displayCardLay")
        self.displayCardLay.setContentsMargins(14, 12, 14, 12)
        self.lblOpticsTag = QLabel(self.cardDisplay)
        self.lblOpticsTag.setObjectName(u"lblOpticsTag")

        self.displayCardLay.addWidget(self.lblOpticsTag)

        self.lblBrightValue = QLabel(self.cardDisplay)
        self.lblBrightValue.setObjectName(u"lblBrightValue")

        self.displayCardLay.addWidget(self.lblBrightValue)

        self.brightRow = QHBoxLayout()
        self.brightRow.setObjectName(u"brightRow")
        self.brightSlider = QSlider(self.cardDisplay)
        self.brightSlider.setObjectName(u"brightSlider")
        self.brightSlider.setMaximum(100)
        self.brightSlider.setValue(80)
        self.brightSlider.setOrientation(Qt.Horizontal)

        self.brightRow.addWidget(self.brightSlider)

        self.btnScreenshot = QPushButton(self.cardDisplay)
        self.btnScreenshot.setObjectName(u"btnScreenshot")

        self.brightRow.addWidget(self.btnScreenshot)


        self.displayCardLay.addLayout(self.brightRow)

        self.lblScreenshotPreview = QLabel(self.cardDisplay)
        self.lblScreenshotPreview.setObjectName(u"lblScreenshotPreview")
        self.lblScreenshotPreview.setMinimumSize(QSize(0, 46))
        self.lblScreenshotPreview.setAlignment(Qt.AlignCenter)

        self.displayCardLay.addWidget(self.lblScreenshotPreview)


        self.controlNodesGrid.addWidget(self.cardDisplay, 0, 1, 1, 1)

        self.cardLauncher = QFrame(self.scrollCommandContents)
        self.cardLauncher.setObjectName(u"cardLauncher")
        self.cardLauncher.setFrameShape(QFrame.StyledPanel)
        self.launcherCardLay = QVBoxLayout(self.cardLauncher)
        self.launcherCardLay.setSpacing(8)
        self.launcherCardLay.setObjectName(u"launcherCardLay")
        self.launcherCardLay.setContentsMargins(14, 12, 14, 12)
        self.lblLaunchTag = QLabel(self.cardLauncher)
        self.lblLaunchTag.setObjectName(u"lblLaunchTag")

        self.launcherCardLay.addWidget(self.lblLaunchTag)

        self.appButtonsGrid = QGridLayout()
        self.appButtonsGrid.setSpacing(6)
        self.appButtonsGrid.setObjectName(u"appButtonsGrid")
        self.btnAppNotepad = QPushButton(self.cardLauncher)
        self.btnAppNotepad.setObjectName(u"btnAppNotepad")

        self.appButtonsGrid.addWidget(self.btnAppNotepad, 0, 0, 1, 1)

        self.btnAppCalc = QPushButton(self.cardLauncher)
        self.btnAppCalc.setObjectName(u"btnAppCalc")

        self.appButtonsGrid.addWidget(self.btnAppCalc, 0, 1, 1, 1)

        self.btnAppExplorer = QPushButton(self.cardLauncher)
        self.btnAppExplorer.setObjectName(u"btnAppExplorer")

        self.appButtonsGrid.addWidget(self.btnAppExplorer, 0, 2, 1, 1)

        self.btnAppTerminal = QPushButton(self.cardLauncher)
        self.btnAppTerminal.setObjectName(u"btnAppTerminal")

        self.appButtonsGrid.addWidget(self.btnAppTerminal, 0, 3, 1, 1)

        self.btnAppTaskMgr = QPushButton(self.cardLauncher)
        self.btnAppTaskMgr.setObjectName(u"btnAppTaskMgr")

        self.appButtonsGrid.addWidget(self.btnAppTaskMgr, 1, 0, 1, 1)

        self.btnAppSettings = QPushButton(self.cardLauncher)
        self.btnAppSettings.setObjectName(u"btnAppSettings")

        self.appButtonsGrid.addWidget(self.btnAppSettings, 1, 1, 1, 1)

        self.btnAppEdge = QPushButton(self.cardLauncher)
        self.btnAppEdge.setObjectName(u"btnAppEdge")

        self.appButtonsGrid.addWidget(self.btnAppEdge, 1, 2, 1, 1)

        self.btnAppChrome = QPushButton(self.cardLauncher)
        self.btnAppChrome.setObjectName(u"btnAppChrome")

        self.appButtonsGrid.addWidget(self.btnAppChrome, 1, 3, 1, 1)


        self.launcherCardLay.addLayout(self.appButtonsGrid)

        self.customLaunchRow = QHBoxLayout()
        self.customLaunchRow.setObjectName(u"customLaunchRow")
        self.editLaunchTarget = QLineEdit(self.cardLauncher)
        self.editLaunchTarget.setObjectName(u"editLaunchTarget")

        self.customLaunchRow.addWidget(self.editLaunchTarget)

        self.btnLaunchTarget = QPushButton(self.cardLauncher)
        self.btnLaunchTarget.setObjectName(u"btnLaunchTarget")

        self.customLaunchRow.addWidget(self.btnLaunchTarget)


        self.launcherCardLay.addLayout(self.customLaunchRow)


        self.controlNodesGrid.addWidget(self.cardLauncher, 1, 0, 1, 1)

        self.cardPower = QFrame(self.scrollCommandContents)
        self.cardPower.setObjectName(u"cardPower")
        self.cardPower.setFrameShape(QFrame.StyledPanel)
        self.powerCardLay = QVBoxLayout(self.cardPower)
        self.powerCardLay.setSpacing(8)
        self.powerCardLay.setObjectName(u"powerCardLay")
        self.powerCardLay.setContentsMargins(14, 12, 14, 12)
        self.lblPowerTag = QLabel(self.cardPower)
        self.lblPowerTag.setObjectName(u"lblPowerTag")

        self.powerCardLay.addWidget(self.lblPowerTag)

        self.powerBtnGrid = QGridLayout()
        self.powerBtnGrid.setSpacing(8)
        self.powerBtnGrid.setObjectName(u"powerBtnGrid")
        self.btnPowerLock = QPushButton(self.cardPower)
        self.btnPowerLock.setObjectName(u"btnPowerLock")

        self.powerBtnGrid.addWidget(self.btnPowerLock, 0, 0, 1, 1)

        self.btnPowerSleep = QPushButton(self.cardPower)
        self.btnPowerSleep.setObjectName(u"btnPowerSleep")

        self.powerBtnGrid.addWidget(self.btnPowerSleep, 0, 1, 1, 1)

        self.btnPowerRestart = QPushButton(self.cardPower)
        self.btnPowerRestart.setObjectName(u"btnPowerRestart")

        self.powerBtnGrid.addWidget(self.btnPowerRestart, 1, 0, 1, 1)

        self.btnPowerShutdown = QPushButton(self.cardPower)
        self.btnPowerShutdown.setObjectName(u"btnPowerShutdown")

        self.powerBtnGrid.addWidget(self.btnPowerShutdown, 1, 1, 1, 1)

        self.btnPowerAbort = QPushButton(self.cardPower)
        self.btnPowerAbort.setObjectName(u"btnPowerAbort")

        self.powerBtnGrid.addWidget(self.btnPowerAbort, 2, 0, 1, 2)


        self.powerCardLay.addLayout(self.powerBtnGrid)


        self.controlNodesGrid.addWidget(self.cardPower, 1, 1, 1, 1)


        self.commandInnerLayout.addLayout(self.controlNodesGrid)

        self.scrollCommand.setWidget(self.scrollCommandContents)

        self.pageCommandLayout.addWidget(self.scrollCommand)

        self.mainStack.addWidget(self.pageCommand)
        self.pageTopology = QWidget()
        self.pageTopology.setObjectName(u"pageTopology")
        self.pageTopologyLay = QVBoxLayout(self.pageTopology)
        self.pageTopologyLay.setObjectName(u"pageTopologyLay")
        self.pageTopologyLay.setContentsMargins(0, 0, 0, 0)
        self.scrollTopology = QScrollArea(self.pageTopology)
        self.scrollTopology.setObjectName(u"scrollTopology")
        self.scrollTopology.setWidgetResizable(True)
        self.scrollTopologyContents = QWidget()
        self.scrollTopologyContents.setObjectName(u"scrollTopologyContents")
        self.topoInnerLay = QVBoxLayout(self.scrollTopologyContents)
        self.topoInnerLay.setSpacing(12)
        self.topoInnerLay.setObjectName(u"topoInnerLay")
        self.agentFlowSvgContainer = QFrame(self.scrollTopologyContents)
        self.agentFlowSvgContainer.setObjectName(u"agentFlowSvgContainer")
        self.agentFlowSvgContainer.setMinimumSize(QSize(0, 320))
        self.agentFlowSvgContainer.setFrameShape(QFrame.StyledPanel)
        self.agentFlowSvgLayout = QVBoxLayout(self.agentFlowSvgContainer)
        self.agentFlowSvgLayout.setObjectName(u"agentFlowSvgLayout")
        self.agentFlowSvgLayout.setContentsMargins(2, 2, 2, 2)

        self.topoInnerLay.addWidget(self.agentFlowSvgContainer)

        self.topoBottomRow = QHBoxLayout()
        self.topoBottomRow.setSpacing(12)
        self.topoBottomRow.setObjectName(u"topoBottomRow")
        self.telemetryCoreSvgContainer = QFrame(self.scrollTopologyContents)
        self.telemetryCoreSvgContainer.setObjectName(u"telemetryCoreSvgContainer")
        self.telemetryCoreSvgContainer.setMinimumSize(QSize(0, 270))
        self.telemetryCoreSvgContainer.setFrameShape(QFrame.StyledPanel)
        self.telemetryCoreSvgLayout = QVBoxLayout(self.telemetryCoreSvgContainer)
        self.telemetryCoreSvgLayout.setObjectName(u"telemetryCoreSvgLayout")
        self.telemetryCoreSvgLayout.setContentsMargins(2, 2, 2, 2)

        self.topoBottomRow.addWidget(self.telemetryCoreSvgContainer)

        self.resourceSankeySvgContainer = QFrame(self.scrollTopologyContents)
        self.resourceSankeySvgContainer.setObjectName(u"resourceSankeySvgContainer")
        self.resourceSankeySvgContainer.setMinimumSize(QSize(0, 270))
        self.resourceSankeySvgContainer.setFrameShape(QFrame.StyledPanel)
        self.resourceSankeySvgLayout = QVBoxLayout(self.resourceSankeySvgContainer)
        self.resourceSankeySvgLayout.setObjectName(u"resourceSankeySvgLayout")
        self.resourceSankeySvgLayout.setContentsMargins(2, 2, 2, 2)

        self.topoBottomRow.addWidget(self.resourceSankeySvgContainer)


        self.topoInnerLay.addLayout(self.topoBottomRow)

        self.scrollTopology.setWidget(self.scrollTopologyContents)

        self.pageTopologyLay.addWidget(self.scrollTopology)

        self.mainStack.addWidget(self.pageTopology)
        self.pageProcesses = QWidget()
        self.pageProcesses.setObjectName(u"pageProcesses")
        self.procPageLay = QVBoxLayout(self.pageProcesses)
        self.procPageLay.setSpacing(12)
        self.procPageLay.setObjectName(u"procPageLay")
        self.procPageLay.setContentsMargins(0, 0, 0, 0)
        self.cardProcessMatrix = QFrame(self.pageProcesses)
        self.cardProcessMatrix.setObjectName(u"cardProcessMatrix")
        self.cardProcessMatrix.setFrameShape(QFrame.StyledPanel)
        self.procCardLay = QVBoxLayout(self.cardProcessMatrix)
        self.procCardLay.setSpacing(10)
        self.procCardLay.setObjectName(u"procCardLay")
        self.procCardLay.setContentsMargins(14, 14, 14, 14)
        self.lblProcHeader = QLabel(self.cardProcessMatrix)
        self.lblProcHeader.setObjectName(u"lblProcHeader")

        self.procCardLay.addWidget(self.lblProcHeader)

        self.procControlsRow = QHBoxLayout()
        self.procControlsRow.setObjectName(u"procControlsRow")
        self.editProcFilter = QLineEdit(self.cardProcessMatrix)
        self.editProcFilter.setObjectName(u"editProcFilter")

        self.procControlsRow.addWidget(self.editProcFilter)

        self.comboProcSort = QComboBox(self.cardProcessMatrix)
        self.comboProcSort.addItem("")
        self.comboProcSort.addItem("")
        self.comboProcSort.setObjectName(u"comboProcSort")

        self.procControlsRow.addWidget(self.comboProcSort)

        self.btnRefreshProc = QPushButton(self.cardProcessMatrix)
        self.btnRefreshProc.setObjectName(u"btnRefreshProc")

        self.procControlsRow.addWidget(self.btnRefreshProc)

        self.btnKillProc = QPushButton(self.cardProcessMatrix)
        self.btnKillProc.setObjectName(u"btnKillProc")

        self.procControlsRow.addWidget(self.btnKillProc)


        self.procCardLay.addLayout(self.procControlsRow)

        self.tableProcesses = QTableWidget(self.cardProcessMatrix)
        self.tableProcesses.setObjectName(u"tableProcesses")

        self.procCardLay.addWidget(self.tableProcesses)


        self.procPageLay.addWidget(self.cardProcessMatrix)

        self.cardWindowOrch = QFrame(self.pageProcesses)
        self.cardWindowOrch.setObjectName(u"cardWindowOrch")
        self.cardWindowOrch.setFrameShape(QFrame.StyledPanel)
        self.winCardLay = QVBoxLayout(self.cardWindowOrch)
        self.winCardLay.setSpacing(8)
        self.winCardLay.setObjectName(u"winCardLay")
        self.winCardLay.setContentsMargins(14, 12, 14, 12)
        self.lblWinHeader = QLabel(self.cardWindowOrch)
        self.lblWinHeader.setObjectName(u"lblWinHeader")

        self.winCardLay.addWidget(self.lblWinHeader)

        self.winControlsRow = QHBoxLayout()
        self.winControlsRow.setObjectName(u"winControlsRow")
        self.btnRefreshWin = QPushButton(self.cardWindowOrch)
        self.btnRefreshWin.setObjectName(u"btnRefreshWin")

        self.winControlsRow.addWidget(self.btnRefreshWin)

        self.btnWinFocus = QPushButton(self.cardWindowOrch)
        self.btnWinFocus.setObjectName(u"btnWinFocus")

        self.winControlsRow.addWidget(self.btnWinFocus)

        self.btnWinMin = QPushButton(self.cardWindowOrch)
        self.btnWinMin.setObjectName(u"btnWinMin")

        self.winControlsRow.addWidget(self.btnWinMin)

        self.btnWinMax = QPushButton(self.cardWindowOrch)
        self.btnWinMax.setObjectName(u"btnWinMax")

        self.winControlsRow.addWidget(self.btnWinMax)

        self.btnWinClose = QPushButton(self.cardWindowOrch)
        self.btnWinClose.setObjectName(u"btnWinClose")

        self.winControlsRow.addWidget(self.btnWinClose)

        self.winSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.winControlsRow.addItem(self.winSpacer)


        self.winCardLay.addLayout(self.winControlsRow)

        self.tableWindows = QTableWidget(self.cardWindowOrch)
        self.tableWindows.setObjectName(u"tableWindows")

        self.winCardLay.addWidget(self.tableWindows)


        self.procPageLay.addWidget(self.cardWindowOrch)

        self.mainStack.addWidget(self.pageProcesses)
        self.pageMcpTerminal = QWidget()
        self.pageMcpTerminal.setObjectName(u"pageMcpTerminal")
        self.mcpTermLay = QVBoxLayout(self.pageMcpTerminal)
        self.mcpTermLay.setSpacing(12)
        self.mcpTermLay.setObjectName(u"mcpTermLay")
        self.mcpTermLay.setContentsMargins(0, 0, 0, 0)
        self.mcpBusSvgContainer = QFrame(self.pageMcpTerminal)
        self.mcpBusSvgContainer.setObjectName(u"mcpBusSvgContainer")
        self.mcpBusSvgContainer.setMinimumSize(QSize(0, 265))
        self.mcpBusSvgContainer.setFrameShape(QFrame.StyledPanel)
        self.mcpBusSvgLayout = QVBoxLayout(self.mcpBusSvgContainer)
        self.mcpBusSvgLayout.setObjectName(u"mcpBusSvgLayout")
        self.mcpBusSvgLayout.setContentsMargins(2, 2, 2, 2)

        self.mcpTermLay.addWidget(self.mcpBusSvgContainer)

        self.mcpTermBottomRow = QHBoxLayout()
        self.mcpTermBottomRow.setSpacing(12)
        self.mcpTermBottomRow.setObjectName(u"mcpTermBottomRow")
        self.cardMcpCfg = QFrame(self.pageMcpTerminal)
        self.cardMcpCfg.setObjectName(u"cardMcpCfg")
        self.cardMcpCfg.setFrameShape(QFrame.StyledPanel)
        self.mcpCfgLay = QVBoxLayout(self.cardMcpCfg)
        self.mcpCfgLay.setSpacing(8)
        self.mcpCfgLay.setObjectName(u"mcpCfgLay")
        self.mcpCfgLay.setContentsMargins(14, 12, 14, 12)
        self.lblMcpHeader = QLabel(self.cardMcpCfg)
        self.lblMcpHeader.setObjectName(u"lblMcpHeader")

        self.mcpCfgLay.addWidget(self.lblMcpHeader)

        self.lblMcpEndpoints = QLabel(self.cardMcpCfg)
        self.lblMcpEndpoints.setObjectName(u"lblMcpEndpoints")

        self.mcpCfgLay.addWidget(self.lblMcpEndpoints)

        self.txtMcpConfig = QPlainTextEdit(self.cardMcpCfg)
        self.txtMcpConfig.setObjectName(u"txtMcpConfig")
        self.txtMcpConfig.setMaximumSize(QSize(16777215, 100))
        self.txtMcpConfig.setReadOnly(True)

        self.mcpCfgLay.addWidget(self.txtMcpConfig)

        self.btnCopyMcpConfig = QPushButton(self.cardMcpCfg)
        self.btnCopyMcpConfig.setObjectName(u"btnCopyMcpConfig")

        self.mcpCfgLay.addWidget(self.btnCopyMcpConfig)

        self.tableMcpTools = QTableWidget(self.cardMcpCfg)
        self.tableMcpTools.setObjectName(u"tableMcpTools")

        self.mcpCfgLay.addWidget(self.tableMcpTools)


        self.mcpTermBottomRow.addWidget(self.cardMcpCfg)

        self.termClipCol = QVBoxLayout()
        self.termClipCol.setSpacing(10)
        self.termClipCol.setObjectName(u"termClipCol")
        self.cardShell = QFrame(self.pageMcpTerminal)
        self.cardShell.setObjectName(u"cardShell")
        self.cardShell.setFrameShape(QFrame.StyledPanel)
        self.shellLay = QVBoxLayout(self.cardShell)
        self.shellLay.setSpacing(8)
        self.shellLay.setObjectName(u"shellLay")
        self.shellLay.setContentsMargins(14, 12, 14, 12)
        self.lblShellHeader = QLabel(self.cardShell)
        self.lblShellHeader.setObjectName(u"lblShellHeader")

        self.shellLay.addWidget(self.lblShellHeader)

        self.presetRow = QHBoxLayout()
        self.presetRow.setObjectName(u"presetRow")
        self.btnPresetSys = QPushButton(self.cardShell)
        self.btnPresetSys.setObjectName(u"btnPresetSys")

        self.presetRow.addWidget(self.btnPresetSys)

        self.btnPresetNet = QPushButton(self.cardShell)
        self.btnPresetNet.setObjectName(u"btnPresetNet")

        self.presetRow.addWidget(self.btnPresetNet)

        self.btnPresetProc = QPushButton(self.cardShell)
        self.btnPresetProc.setObjectName(u"btnPresetProc")

        self.presetRow.addWidget(self.btnPresetProc)

        self.btnPresetDisk = QPushButton(self.cardShell)
        self.btnPresetDisk.setObjectName(u"btnPresetDisk")

        self.presetRow.addWidget(self.btnPresetDisk)


        self.shellLay.addLayout(self.presetRow)

        self.shellInputRow = QHBoxLayout()
        self.shellInputRow.setObjectName(u"shellInputRow")
        self.editShellCmd = QLineEdit(self.cardShell)
        self.editShellCmd.setObjectName(u"editShellCmd")
       

        self.shellInputRow.addWidget(self.editShellCmd)

        self.btnRunShell = QPushButton(self.cardShell)
        self.btnRunShell.setObjectName(u"btnRunShell")

        self.shellInputRow.addWidget(self.btnRunShell)


        self.shellLay.addLayout(self.shellInputRow)

        self.txtShellOutput = QPlainTextEdit(self.cardShell)
        self.txtShellOutput.setObjectName(u"txtShellOutput")
        self.txtShellOutput.setReadOnly(True)

        self.shellLay.addWidget(self.txtShellOutput)


        self.termClipCol.addWidget(self.cardShell)

        self.cardClipboard = QFrame(self.pageMcpTerminal)
        self.cardClipboard.setObjectName(u"cardClipboard")
        self.cardClipboard.setFrameShape(QFrame.StyledPanel)
        self.clipLay = QVBoxLayout(self.cardClipboard)
        self.clipLay.setSpacing(8)
        self.clipLay.setObjectName(u"clipLay")
        self.clipLay.setContentsMargins(14, 10, 14, 10)
        self.lblClipHeader = QLabel(self.cardClipboard)
        self.lblClipHeader.setObjectName(u"lblClipHeader")

        self.clipLay.addWidget(self.lblClipHeader)

        self.editClipboard = QPlainTextEdit(self.cardClipboard)
        self.editClipboard.setObjectName(u"editClipboard")
        self.editClipboard.setMaximumSize(QSize(16777215, 68))

        self.clipLay.addWidget(self.editClipboard)

        self.clipBtnRow = QHBoxLayout()
        self.clipBtnRow.setObjectName(u"clipBtnRow")
        self.btnReadClip = QPushButton(self.cardClipboard)
        self.btnReadClip.setObjectName(u"btnReadClip")

        self.clipBtnRow.addWidget(self.btnReadClip)

        self.btnWriteClip = QPushButton(self.cardClipboard)
        self.btnWriteClip.setObjectName(u"btnWriteClip")

        self.clipBtnRow.addWidget(self.btnWriteClip)


        self.clipLay.addLayout(self.clipBtnRow)


        self.termClipCol.addWidget(self.cardClipboard)


        self.mcpTermBottomRow.addLayout(self.termClipCol)


        self.mcpTermLay.addLayout(self.mcpTermBottomRow)

        self.mainStack.addWidget(self.pageMcpTerminal)
        self.centerSplitter.addWidget(self.mainStack)
        self.eventDockFrame = QFrame(self.centerSplitter)
        self.eventDockFrame.setObjectName(u"eventDockFrame")
        self.eventDockFrame.setMinimumSize(QSize(250, 0))
        self.eventDockFrame.setMaximumSize(QSize(280, 16777215))
        self.eventDockFrame.setFrameShape(QFrame.StyledPanel)
        self.eventDockLay = QVBoxLayout(self.eventDockFrame)
        self.eventDockLay.setSpacing(8)
        self.eventDockLay.setObjectName(u"eventDockLay")
        self.eventDockLay.setContentsMargins(12, 12, 12, 12)
        self.lblEventStream = QLabel(self.eventDockFrame)
        self.lblEventStream.setObjectName(u"lblEventStream")

        self.eventDockLay.addWidget(self.lblEventStream)

        self.txtEventLog = QPlainTextEdit(self.eventDockFrame)
        self.txtEventLog.setObjectName(u"txtEventLog")
        self.txtEventLog.setReadOnly(True)

        self.eventDockLay.addWidget(self.txtEventLog)

        self.btnClearLog = QPushButton(self.eventDockFrame)
        self.btnClearLog.setObjectName(u"btnClearLog")

        self.eventDockLay.addWidget(self.btnClearLog)

        self.centerSplitter.addWidget(self.eventDockFrame)

        self.workspaceCol.addWidget(self.centerSplitter)


        self.rootLayout.addLayout(self.workspaceCol)

        NexusWindow.setCentralWidget(self.centralwidget)

        self.retranslateUi(NexusWindow)

        self.mainStack.setCurrentIndex(0)


        QMetaObject.connectSlotsByName(NexusWindow)
    # setupUi

    def retranslateUi(self, NexusWindow):
        NexusWindow.setWindowTitle(QCoreApplication.translate("NexusWindow", u"NEXUS-OS // Neural Sci-Fi Computer Controller (Figma Edition)", None))
        self.lblBrandTitle.setText(QCoreApplication.translate("NexusWindow", u"NEXUS NODES", None))
        self.lblBrandSub.setText(QCoreApplication.translate("NexusWindow", u"// NEURAL SYS CONTROLLER", None))
        self.lblNavWorkspace.setText(QCoreApplication.translate("NexusWindow", u"WORKSPACE", None))
        self.btnNavCommand.setText(QCoreApplication.translate("NexusWindow", u"01  Command Deck", None))
        self.btnNavTopology.setText(QCoreApplication.translate("NexusWindow", u"02  Agent Topology", None))
        self.btnNavProcesses.setText(QCoreApplication.translate("NexusWindow", u"03  Process Matrix", None))
        self.btnNavMcp.setText(QCoreApplication.translate("NexusWindow", u"04  MCP & Terminal", None))
        self.lblSideTelemetry.setText(QCoreApplication.translate("NexusWindow", u"LIVE TELEMETRY", None))
        self.lblSideCpu.setText(QCoreApplication.translate("NexusWindow", u"CPU: 18.4%", None))
        self.lblSideRam.setText(QCoreApplication.translate("NexusWindow", u"RAM: 42.0%", None))
        self.lblSideDisk.setText(QCoreApplication.translate("NexusWindow", u"DISK: 51.2%", None))
        self.lblSideMcp.setText(QCoreApplication.translate("NexusWindow", u"\u25cf FASTMCP :8765 ONLINE", None))
        self.lblStatusOnline.setText(QCoreApplication.translate("NexusWindow", u"\u25cf SYS.ONLINE // NEXUS.CONSOLE v4.0", None))
        self.lblHostMeta.setText(QCoreApplication.translate("NexusWindow", u"HOST: ABHISHEK-PC  |  OS: Windows 11  |  IP: 192.168.1.24", None))
        self.editQuickCmd.setPlaceholderText(QCoreApplication.translate("NexusWindow", u"Quick Cmd (Ctrl+K): mute, lock, mcp...", None))
        self.lblMcpPill.setText(QCoreApplication.translate("NexusWindow", u"\u25cf FASTMCP :8765 | 0", None))
        self.lblClock.setText(QCoreApplication.translate("NexusWindow", u"15:14:22", None))
        self.btnToggleLog.setText(QCoreApplication.translate("NexusWindow", u"STREAM", None))
        self.lblAlertText.setText(QCoreApplication.translate("NexusWindow", u"[HUD] READY", None))
        self.btnAckAlert.setText(QCoreApplication.translate("NexusWindow", u"ACKNOWLEDGE", None))
        self.lblKpi1Head.setText(QCoreApplication.translate("NexusWindow", u"01 // CPU ENGINE", None))
        self.lblKpiCpu.setText(QCoreApplication.translate("NexusWindow", u"18.4%", None))
        self.lblKpiCpuSub.setText(QCoreApplication.translate("NexusWindow", u"3400 MHz \u2022 12 CORES", None))
        self.lblKpi2Head.setText(QCoreApplication.translate("NexusWindow", u"02 // MEMORY POOL", None))
        self.lblKpiRam.setText(QCoreApplication.translate("NexusWindow", u"13.4 / 32 GB", None))
        self.lblKpiRamSub.setText(QCoreApplication.translate("NexusWindow", u"RAM 42% \u2022 DISK 51%", None))
        self.lblKpi3Head.setText(QCoreApplication.translate("NexusWindow", u"03 // NETWORK I/O", None))
        self.lblKpiNet.setText(QCoreApplication.translate("NexusWindow", u"\u219114.2  \u219384.6", None))
        self.lblKpiNetSub.setText(QCoreApplication.translate("NexusWindow", u"KB/s \u2022 PROCS: 148", None))
        self.lblKpi4Head.setText(QCoreApplication.translate("NexusWindow", u"04 // MCP TELEMETRY", None))
        self.lblKpiMcp.setText(QCoreApplication.translate("NexusWindow", u"0 CALLS", None))
        self.lblKpiMcpSub.setText(QCoreApplication.translate("NexusWindow", u"LAST: STANDBY", None))
        self.lblAudioTag.setText(QCoreApplication.translate("NexusWindow", u"NODE 01 // AUDIO ENGINE", None))
        self.lblVolValue.setText(QCoreApplication.translate("NexusWindow", u"Master Volume: 68%", None))
        self.btnMute.setText(QCoreApplication.translate("NexusWindow", u"MUTE", None))
        self.btnMediaPrev.setText(QCoreApplication.translate("NexusWindow", u"<< PREV", None))
        self.btnMediaPlay.setText(QCoreApplication.translate("NexusWindow", u"PLAY / PAUSE", None))
        self.btnMediaNext.setText(QCoreApplication.translate("NexusWindow", u"NEXT >>", None))
        self.btnMediaStop.setText(QCoreApplication.translate("NexusWindow", u"STOP", None))
        self.lblOpticsTag.setText(QCoreApplication.translate("NexusWindow", u"NODE 02 // OPTICS & DISPLAY", None))
        self.lblBrightValue.setText(QCoreApplication.translate("NexusWindow", u"Display Luminance: 80%", None))
        self.btnScreenshot.setText(QCoreApplication.translate("NexusWindow", u"CAPTURE SCREEN", None))
        self.lblScreenshotPreview.setText(QCoreApplication.translate("NexusWindow", u"SCREENSHOT BUFFER READY", None))
        self.lblLaunchTag.setText(QCoreApplication.translate("NexusWindow", u"NODE 03 // APP & URL DISPATCHER", None))
        self.btnAppNotepad.setText(QCoreApplication.translate("NexusWindow", u"NOTEPAD", None))
        self.btnAppCalc.setText(QCoreApplication.translate("NexusWindow", u"CALC", None))
        self.btnAppExplorer.setText(QCoreApplication.translate("NexusWindow", u"EXPLORER", None))
        self.btnAppTerminal.setText(QCoreApplication.translate("NexusWindow", u"TERMINAL", None))
        self.btnAppTaskMgr.setText(QCoreApplication.translate("NexusWindow", u"TASK MGR", None))
        self.btnAppSettings.setText(QCoreApplication.translate("NexusWindow", u"SETTINGS", None))
        self.btnAppEdge.setText(QCoreApplication.translate("NexusWindow", u"EDGE", None))
        self.btnAppChrome.setText(QCoreApplication.translate("NexusWindow", u"CHROME", None))
        self.editLaunchTarget.setPlaceholderText(QCoreApplication.translate("NexusWindow", u"Executable path or https:// URL...", None))
        self.btnLaunchTarget.setText(QCoreApplication.translate("NexusWindow", u"DISPATCH", None))
        self.lblPowerTag.setText(QCoreApplication.translate("NexusWindow", u"NODE 04 // CIRCUIT BREAKER & POWER", None))
        self.btnPowerLock.setText(QCoreApplication.translate("NexusWindow", u"LOCK WORKSTATION", None))
        self.btnPowerSleep.setText(QCoreApplication.translate("NexusWindow", u"SLEEP MODE", None))
        self.btnPowerRestart.setText(QCoreApplication.translate("NexusWindow", u"RESTART (10s)", None))
        self.btnPowerShutdown.setText(QCoreApplication.translate("NexusWindow", u"SHUTDOWN (10s)", None))
        self.btnPowerAbort.setText(QCoreApplication.translate("NexusWindow", u"ABORT PENDING SHUTDOWN", None))
        self.lblProcHeader.setText(QCoreApplication.translate("NexusWindow", u"RUNNING PROCESSES MATRIX", None))
        self.editProcFilter.setPlaceholderText(QCoreApplication.translate("NexusWindow", u"Live filter by process name or PID...", None))
        self.comboProcSort.setItemText(0, QCoreApplication.translate("NexusWindow", u"cpu", None))
        self.comboProcSort.setItemText(1, QCoreApplication.translate("NexusWindow", u"memory", None))

        self.btnRefreshProc.setText(QCoreApplication.translate("NexusWindow", u"REFRESH", None))
        self.btnKillProc.setText(QCoreApplication.translate("NexusWindow", u"TERMINATE PID", None))
        self.lblWinHeader.setText(QCoreApplication.translate("NexusWindow", u"DESKTOP WINDOW ORCHESTRATOR", None))
        self.btnRefreshWin.setText(QCoreApplication.translate("NexusWindow", u"SCAN WINDOWS", None))
        self.btnWinFocus.setText(QCoreApplication.translate("NexusWindow", u"FOCUS", None))
        self.btnWinMin.setText(QCoreApplication.translate("NexusWindow", u"MINIMIZE", None))
        self.btnWinMax.setText(QCoreApplication.translate("NexusWindow", u"MAXIMIZE", None))
        self.btnWinClose.setText(QCoreApplication.translate("NexusWindow", u"CLOSE", None))
        self.lblMcpHeader.setText(QCoreApplication.translate("NexusWindow", u"FASTMCP CONNECTION & TOOL REGISTRY", None))
        self.lblMcpEndpoints.setText(QCoreApplication.translate("NexusWindow", u"HTTP: http://127.0.0.1:8765/mcp  |  STDIO: main.py --stdio", None))
        self.btnCopyMcpConfig.setText(QCoreApplication.translate("NexusWindow", u"COPY ANTIGRAVITY MCP CONFIG JSON", None))
        self.lblShellHeader.setText(QCoreApplication.translate("NexusWindow", u"POWERSHELL TACTICAL TERMINAL", None))
        self.btnPresetSys.setText(QCoreApplication.translate("NexusWindow", u"SYSTEM INFO", None))
        self.btnPresetNet.setText(QCoreApplication.translate("NexusWindow", u"NETWORK IP", None))
        self.btnPresetProc.setText(QCoreApplication.translate("NexusWindow", u"TOP CPU", None))
        self.btnPresetDisk.setText(QCoreApplication.translate("NexusWindow", u"DISK DRIVES", None))
        self.editShellCmd.setPlaceholderText(QCoreApplication.translate("NexusWindow", u"Enter PowerShell command and press Enter...", None))
        self.btnRunShell.setText(QCoreApplication.translate("NexusWindow", u"EXECUTE", None))
        self.lblClipHeader.setText(QCoreApplication.translate("NexusWindow", u"SYSTEM CLIPBOARD SYNC", None))
        self.btnReadClip.setText(QCoreApplication.translate("NexusWindow", u"READ CLIPBOARD", None))
        self.btnWriteClip.setText(QCoreApplication.translate("NexusWindow", u"WRITE TO CLIPBOARD", None))
        self.lblEventStream.setText(QCoreApplication.translate("NexusWindow", u"LIVE HUD & MCP STREAM", None))
        self.btnClearLog.setText(QCoreApplication.translate("NexusWindow", u"CLEAR STREAM", None))
    # retranslateUi

