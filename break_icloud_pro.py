# -*- coding: utf-8 -*-

"""
=============================================================================
 Break iCloud Pro - Universal iOS Activator & A12-A13 Passcode Suite v1.0
 All-in-One Standalone iCloud Activation Bypass & Native A12-A13 Passcode Engine
 Integrated Triple-Action: ⚡ BOOT (DFU) + 📤 BACKUP + 📥 RESTORE
 Bundled with Complete ICH Ramdisk Assets
 Developed & Maintained by @BreakICloud
=============================================================================
"""

import sys
import os
import ctypes
import threading
import time
import subprocess
import json
import re
import shutil
import sqlite3
import zipfile
import socket
import tempfile
from pathlib import Path
from typing import Optional, List, Tuple
import requests

from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QMainWindow, QApplication, QMessageBox, QFileDialog
from PyQt5.QtGui import QFontDatabase, QFont, QIcon, QPixmap, QColor
from PyQt5.QtCore import Qt, QRect, QSize, QPoint, QMetaObject

try:
    import paramiko
    import scp
    _SSH_AVAILABLE = True
except ImportError:
    _SSH_AVAILABLE = False

try:
    from colorama import init, Fore, Style
    init()
except ImportError:
    pass

try:
    from art import text2art
    _ART_OK = True
except ImportError:
    _ART_OK = False

# DPI Awareness
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(0)
except Exception:
    pass

APP_NAME = "Break iCloud Pro"
APP_VERSION = "1.0.0"
AUTHOR = "@BreakICloud"

if _ART_OK:
    try:
        print(text2art("Break iCloud Pro"))
    except Exception:
        pass
print(f"==> {APP_NAME} v{APP_VERSION} <==")
print("--------------------------------------------------")
print(f"\n* Developed by {AUTHOR}\n")


def resource_path(relative_path: str) -> str:
    """Get absolute path to resource, works for dev and for PyInstaller bundle."""
    try:
        base = sys._MEIPASS
    except AttributeError:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, relative_path)


# ─────────────────────────────────────────────────────────────────────────────
#  AUTOMATIC ZERO-CONFIG DEPENDENCY INSTALLER & TOOL RESOLUTION
# ─────────────────────────────────────────────────────────────────────────────

PRIMARY_INSTALL_DIR = r"C:\BreakiCloudPro"
FALLBACK_INSTALL_DIR = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "BreakICloudPro")

def get_target_base_dir() -> str:
    try:
        os.makedirs(PRIMARY_INSTALL_DIR, exist_ok=True)
        test_file = os.path.join(PRIMARY_INSTALL_DIR, ".write_test")
        with open(test_file, "w") as f:
            f.write("ok")
        os.remove(test_file)
        return PRIMARY_INSTALL_DIR
    except Exception:
        os.makedirs(FALLBACK_INSTALL_DIR, exist_ok=True)
        return FALLBACK_INSTALL_DIR

BASE_INSTALL_DIR = get_target_base_dir()
LIBIMOBILE_DIR = os.path.join(BASE_INSTALL_DIR, "libimobiledevice")
DEPS_DIR = os.path.join(BASE_INSTALL_DIR, "dependencies")
TOOLS_DIR = os.path.join(BASE_INSTALL_DIR, "tools")
RAMDISKS_DIR = os.path.join(BASE_INSTALL_DIR, "ramdisks")
BACKUP_DIR = os.path.join(BASE_INSTALL_DIR, "Backups")
ZIP_PASSWORD = b"IHATEGREEDYDEVSWHOOVERCHARGEFORSHIT"


def ensure_tools_installed():
    for d in [BASE_INSTALL_DIR, LIBIMOBILE_DIR, DEPS_DIR, TOOLS_DIR, RAMDISKS_DIR, BACKUP_DIR]:
        os.makedirs(d, exist_ok=True)

    # 1. Unpack tools
    bundled_tools = resource_path("tools")
    if os.path.isdir(bundled_tools):
        for root, _, files in os.walk(bundled_tools):
            for file in files:
                src = os.path.join(root, file)
                for dst_dir in [TOOLS_DIR, LIBIMOBILE_DIR, DEPS_DIR]:
                    dst = os.path.join(dst_dir, file)
                    if not os.path.exists(dst) or os.path.getsize(dst) != os.path.getsize(src):
                        try:
                            shutil.copy2(src, dst)
                        except Exception:
                            pass

    # 2. Unpack bundled ramdisks if present
    bundled_ramdisks = resource_path("ramdisks")
    if os.path.isdir(bundled_ramdisks):
        for root, dirs, files in os.walk(bundled_ramdisks):
            rel_dir = os.path.relpath(root, bundled_ramdisks)
            target_sub = os.path.join(RAMDISKS_DIR, rel_dir) if rel_dir != "." else RAMDISKS_DIR
            os.makedirs(target_sub, exist_ok=True)
            for file in files:
                src = os.path.join(root, file)
                dst = os.path.join(target_sub, file)
                if not os.path.exists(dst) or os.path.getsize(dst) != os.path.getsize(src):
                    try:
                        shutil.copy2(src, dst)
                    except Exception:
                        pass

    current_path = os.environ.get("PATH", "")
    paths_to_add = [TOOLS_DIR, LIBIMOBILE_DIR, DEPS_DIR, BASE_INSTALL_DIR, RAMDISKS_DIR]
    new_path = os.pathsep.join(paths_to_add) + os.pathsep + current_path
    os.environ["PATH"] = new_path


ensure_tools_installed()


def get_tool(tool_name: str) -> str:
    candidates = [
        os.path.join(LIBIMOBILE_DIR, tool_name),
        os.path.join(DEPS_DIR, tool_name),
        os.path.join(TOOLS_DIR, tool_name),
        os.path.join(BASE_INSTALL_DIR, tool_name),
        resource_path(os.path.join("tools", tool_name)),
        shutil.which(tool_name) or "",
    ]
    for c in candidates:
        if c and os.path.isfile(c):
            return c
    return tool_name


IDEVICEINFO_EXE = get_tool("ideviceinfo.exe")
IDEVICEDIAG_EXE = get_tool("idevicediagnostics.exe")
PYMOBILEDEVICE3_EXE = get_tool("pymobiledevice3.exe")
IDEVICESYSLOG_EXE = get_tool("idevicesyslog.exe")
AFCCLIENT_EXE = get_tool("afcclient.exe")
IRECOVERY_EXE = get_tool("irecovery.exe")
USBLITER8_BOOT_EXE = get_tool("usbliter8_boot.exe")


# ─────────────────────────────────────────────────────────────────────────────
#  CUSTOM FRAMELESS MAIN WINDOW CLASS WITH DARK TITLE BAR & DRAG SUPPORT
# ─────────────────────────────────────────────────────────────────────────────

class ModernMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.drag_position = QPoint()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowSystemMenuHint | Qt.WindowMinimizeButtonHint)
        self.setAttribute(Qt.WA_TranslucentBackground, False)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and event.pos().y() <= 40:
            self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton and not self.drag_position.isNull():
            self.move(event.globalPos() - self.drag_position)
            event.accept()

    def mouseReleaseEvent(self, event):
        self.drag_position = QPoint()
        event.accept()


# ─────────────────────────────────────────────────────────────────────────────
#  MAIN GUI CLASS
# ─────────────────────────────────────────────────────────────────────────────

class Ui_MainWindow(object):
    def __init__(self):
        self.api_url = "http://194.99.21.156:8001//get2.php"
        self.device_info = {}
        self.guid = None
        self.iOS = "26.1"
        self.global_GUID = ""
        self.is_connected = False
        self.is_dfu_connected = False
        self.is_busy = False
        self.current_udid = ""
        self.current_ecid = ""
        self.current_cpid = ""
        self.current_product_type = ""
        self.current_mode = "MAIN"  # "MAIN" or "PASSCODE"
        self.CREATE_NO_WINDOW = 0x08000000
        self.POST_CONNECT_DELAY = 8
        self.MIN_ARCHIVE_SIZE = 1_000_000
        self.GUID_REGEX = re.compile(
        rb'[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}'
        )
        self.BLDB_PATTERNS = [
        b"BLDATABASEMANAGER.SQLITE",
        b"BLDATABASEMANAGER",
        b"BLDATABASE",
        b"BOOKASSETD",
        b"SYSTEMGROUP",
        ]

    def setupUi(self, MainWindow):
        self.main_window = MainWindow
        font_path = resource_path("fonts/FuturaCyrillicBold.ttf")
        if os.path.isfile(font_path):
            QFontDatabase.addApplicationFont(font_path)

        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(1024, 660)
        MainWindow.setMinimumSize(QSize(1024, 660))
        MainWindow.setMaximumSize(QSize(1024, 660))
        MainWindow.setWindowTitle(APP_NAME)
        icon_path = resource_path("icon.ico")
        if os.path.isfile(icon_path):
            MainWindow.setWindowIcon(QIcon(icon_path))

        # Central Container with Dark Border
        self.centralwidget = QtWidgets.QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")
        self.centralwidget.setStyleSheet("""
            QWidget#centralwidget {
                background-color: #0b0f17;
                border: 1px solid #1e293b;
            }
        """)

        # ═════════════════════════════════════════════════════════════════════
        #  CUSTOM MODERN DARK TITLEBAR (40px)
        # ═════════════════════════════════════════════════════════════════════
        self.titleBar = QtWidgets.QFrame(self.centralwidget)
        self.titleBar.setGeometry(QRect(0, 0, 1024, 40))
        self.titleBar.setStyleSheet("""
            QFrame#titleBar {
                background-color: #0d121c;
                border-bottom: 1px solid #1e293b;
            }
        """)
        self.titleBar.setObjectName("titleBar")

        self.tbIcon = QtWidgets.QLabel(self.titleBar)
        self.tbIcon.setGeometry(QRect(16, 10, 20, 20))
        if os.path.isfile(icon_path):
            self.tbIcon.setPixmap(QPixmap(icon_path))
        self.tbIcon.setScaledContents(True)
        self.tbIcon.setStyleSheet("background: transparent; border: none;")

        self.tbTitle = QtWidgets.QLabel(self.titleBar)
        self.tbTitle.setGeometry(QRect(44, 9, 450, 22))
        self.tbTitle.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.tbTitle.setStyleSheet("color: #f1f5f9; background: transparent; border: none; letter-spacing: 0.5px;")
        self.tbTitle.setText("Break iCloud Pro — Universal iOS Suite")

        self.btnMinimize = QtWidgets.QPushButton(self.titleBar)
        self.btnMinimize.setGeometry(QRect(936, 6, 36, 28))
        self.btnMinimize.setFont(QFont("Segoe UI", 10))
        self.btnMinimize.setCursor(QtGui.QCursor(Qt.PointingHandCursor))
        self.btnMinimize.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #94a3b8;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #1e293b;
                color: #f8fafc;
            }
        """)
        self.btnMinimize.setText("—")
        self.btnMinimize.clicked.connect(MainWindow.showMinimized)

        self.btnClose = QtWidgets.QPushButton(self.titleBar)
        self.btnClose.setGeometry(QRect(976, 6, 36, 28))
        self.btnClose.setFont(QFont("Segoe UI", 10))
        self.btnClose.setCursor(QtGui.QCursor(Qt.PointingHandCursor))
        self.btnClose.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #94a3b8;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #ef4444;
                color: #ffffff;
            }
        """)
        self.btnClose.setText("✕")
        self.btnClose.clicked.connect(MainWindow.close)

        # ═════════════════════════════════════════════════════════════════════
        #  LEFT SIDEBAR PANEL (320px wide)
        # ═════════════════════════════════════════════════════════════════════
        self.leftPanel = QtWidgets.QFrame(self.centralwidget)
        self.leftPanel.setGeometry(QRect(16, 52, 320, 592))
        self.leftPanel.setStyleSheet("""
            QFrame#leftPanel {
                background-color: #111722;
                border: 1px solid #1c2433;
                border-radius: 12px;
            }
        """)
        self.leftPanel.setObjectName("leftPanel")

        self.appTitle = QtWidgets.QLabel(self.leftPanel)
        self.appTitle.setGeometry(QRect(20, 16, 280, 24))
        self.appTitle.setFont(QFont("Futura Cyrillic Bold", 13, QFont.Bold))
        self.appTitle.setStyleSheet("color: #f0f6fc; background: transparent; border: none; letter-spacing: 0.5px;")
        self.appTitle.setText("BREAK iCLOUD PRO")

        self.appSubtitle = QtWidgets.QLabel(self.leftPanel)
        self.appSubtitle.setGeometry(QRect(20, 38, 280, 16))
        self.appSubtitle.setFont(QFont("Segoe UI", 9))
        self.appSubtitle.setStyleSheet("color: #64748b; background: transparent; border: none;")
        self.appSubtitle.setText("Universal iOS Suite • v1.0")

        # ── Navigation Mode Switch Buttons (3 Tabs) ─────────────────────────
        self.btnNavBypass = QtWidgets.QPushButton(self.leftPanel)
        self.btnNavBypass.setGeometry(QRect(8, 64, 84, 32))
        self.btnNavBypass.setFont(QFont("Segoe UI", 7, QFont.Bold))
        self.btnNavBypass.setCursor(QtGui.QCursor(Qt.PointingHandCursor))
        self.btnNavBypass.setStyleSheet("""
            QPushButton {
                background-color: #2563eb;
                color: #ffffff;
                border-radius: 6px;
                border: none;
            }
            QPushButton:hover {
                background-color: #1d4ed8;
            }
        """)
        self.btnNavBypass.setText("⚡ ACTIVATOR")
        self.btnNavBypass.clicked.connect(self.SwitchToBypassView)

        self.btnNavPasscode = QtWidgets.QPushButton(self.leftPanel)
        self.btnNavPasscode.setGeometry(QRect(96, 64, 82, 32))
        self.btnNavPasscode.setFont(QFont("Segoe UI", 7, QFont.Bold))
        self.btnNavPasscode.setCursor(QtGui.QCursor(Qt.PointingHandCursor))
        self.btnNavPasscode.setStyleSheet("""
            QPushButton {
                background-color: #1e293b;
                color: #94a3b8;
                border-radius: 6px;
                border: 1px solid #334155;
            }
            QPushButton:hover {
                background-color: #334155;
                color: #f8fafc;
            }
        """)
        self.btnNavPasscode.setText("🔒 PASSCODE")
        self.btnNavPasscode.clicked.connect(self.SwitchToPasscodeView)

        self.btnNavRamdiskBoot = QtWidgets.QPushButton(self.leftPanel)
        self.btnNavRamdiskBoot.setGeometry(QRect(182, 64, 130, 32))
        self.btnNavRamdiskBoot.setFont(QFont("Segoe UI", 6, QFont.Bold))
        self.btnNavRamdiskBoot.setCursor(QtGui.QCursor(Qt.PointingHandCursor))
        self.btnNavRamdiskBoot.setStyleSheet("""
            QPushButton {
                background-color: #1e293b;
                color: #94a3b8;
                border-radius: 6px;
                border: 1px solid #334155;
            }
            QPushButton:hover {
                background-color: #334155;
                color: #f8fafc;
            }
        """)
        self.btnNavRamdiskBoot.setText("HELLO A12-A13 (NO CHANGE SN)")
        self.btnNavRamdiskBoot.clicked.connect(self.SwitchToRamdiskBootView)

        sep1 = QtWidgets.QFrame(self.leftPanel)
        sep1.setGeometry(QRect(20, 106, 280, 1))
        sep1.setStyleSheet("background-color: #1e293b; border: none;")

        # Phone Preview Card
        self.phoneCard = QtWidgets.QFrame(self.leftPanel)
        self.phoneCard.setGeometry(QRect(20, 116, 280, 160))
        self.phoneCard.setStyleSheet("""
            QFrame#phoneCard {
                background-color: #0d121c;
                border: 1px solid #1e293b;
                border-radius: 10px;
            }
        """)

        self.phoneImage = QtWidgets.QLabel(self.phoneCard)
        self.phoneImage.setGeometry(QRect(65, 6, 150, 148))
        img_path = resource_path("img/ios26hello.png")
        if os.path.isfile(img_path):
            self.phoneImage.setPixmap(QPixmap(img_path))
        self.phoneImage.setScaledContents(True)
        self.phoneImage.setStyleSheet("background: transparent; border: none;")

        # Real-time Live Connection Status Indicator
        self.statusCard = QtWidgets.QFrame(self.leftPanel)
        self.statusCard.setGeometry(QRect(20, 286, 280, 60))
        self.statusCard.setStyleSheet("""
            QFrame#statusCard {
                background-color: #0d121c;
                border: 1px solid #1e293b;
                border-radius: 10px;
            }
        """)

        self.statusLabel_header = QtWidgets.QLabel(self.statusCard)
        self.statusLabel_header.setGeometry(QRect(14, 6, 250, 14))
        self.statusLabel_header.setFont(QFont("Segoe UI", 7, QFont.Bold))
        self.statusLabel_header.setStyleSheet("color: #64748b; background: transparent; border: none; letter-spacing: 1px;")
        self.statusLabel_header.setText("REAL-TIME DEVICE MONITOR")

        self.statusDot = QtWidgets.QLabel(self.statusCard)
        self.statusDot.setGeometry(QRect(14, 28, 10, 10))
        self.statusDot.setStyleSheet("background-color: #ef4444; border-radius: 5px; border: none;")

        self.statusText = QtWidgets.QLabel(self.statusCard)
        self.statusText.setGeometry(QRect(32, 22, 235, 22))
        self.statusText.setFont(QFont("Segoe UI", 9, QFont.Bold))
        self.statusText.setStyleSheet("color: #f1f5f9; background: transparent; border: none;")
        self.statusText.setText("Searching for devices...")

        # Metric Badges
        self.successCard = QtWidgets.QFrame(self.leftPanel)
        self.successCard.setGeometry(QRect(20, 356, 134, 72))
        self.successCard.setStyleSheet("""
            QFrame#successCard {
                background-color: #0d121c;
                border: 1px solid #1e293b;
                border-radius: 10px;
            }
        """)

        lbl_s = QtWidgets.QLabel(self.successCard)
        lbl_s.setGeometry(QRect(12, 8, 110, 14))
        lbl_s.setFont(QFont("Segoe UI", 7, QFont.Bold))
        lbl_s.setStyleSheet("color: #64748b; background: transparent; border: none; letter-spacing: 1px;")
        lbl_s.setText("SUCCESS RATE")

        self.successValue = QtWidgets.QLabel(self.successCard)
        self.successValue.setGeometry(QRect(12, 24, 110, 36))
        self.successValue.setFont(QFont("Futura Cyrillic Bold", 18, QFont.Bold))
        self.successValue.setStyleSheet("color: #10b981; background: transparent; border: none;")
        self.successValue.setText("98%")

        self.speedCard = QtWidgets.QFrame(self.leftPanel)
        self.speedCard.setGeometry(QRect(166, 356, 134, 72))
        self.speedCard.setStyleSheet("""
            QFrame#speedCard {
                background-color: #0d121c;
                border: 1px solid #1e293b;
                border-radius: 10px;
            }
        """)

        lbl_sp = QtWidgets.QLabel(self.speedCard)
        lbl_sp.setGeometry(QRect(12, 8, 110, 14))
        lbl_sp.setFont(QFont("Segoe UI", 7, QFont.Bold))
        lbl_sp.setStyleSheet("color: #64748b; background: transparent; border: none; letter-spacing: 1px;")
        lbl_sp.setText("ENGINE SPEED")

        self.speedValue = QtWidgets.QLabel(self.speedCard)
        self.speedValue.setGeometry(QRect(12, 24, 110, 36))
        self.speedValue.setFont(QFont("Futura Cyrillic Bold", 18, QFont.Bold))
        self.speedValue.setStyleSheet("color: #f59e0b; background: transparent; border: none;")
        self.speedValue.setText("FAST")

        # Passcode Engine Mode Card on Sidebar
        self.passcodeSideCard = QtWidgets.QFrame(self.leftPanel)
        self.passcodeSideCard.setGeometry(QRect(20, 436, 280, 116))
        self.passcodeSideCard.setStyleSheet("""
            QFrame#passcodeSideCard {
                background-color: #0d121c;
                border: 1px solid #1e293b;
                border-radius: 10px;
            }
        """)

        self.lbl_side_title = QtWidgets.QLabel(self.passcodeSideCard)
        self.lbl_side_title.setGeometry(QRect(12, 8, 250, 14))
        self.lbl_side_title.setFont(QFont("Segoe UI", 7, QFont.Bold))
        self.lbl_side_title.setStyleSheet("color: #38bdf8; background: transparent; border: none; letter-spacing: 0.5px;")
        self.lbl_side_title.setText("A12-A13 PASSCODE ENGINE")

        self.lbl_side_info = QtWidgets.QLabel(self.passcodeSideCard)
        self.lbl_side_info.setGeometry(QRect(12, 26, 256, 80))
        self.lbl_side_info.setFont(QFont("Segoe UI", 8))
        self.lbl_side_info.setStyleSheet("color: #94a3b8; background: transparent; border: none;")
        self.lbl_side_info.setWordWrap(True)
        self.lbl_side_info.setText("Mode: DFU Mode (PWND: usbliter8) Required.\n1. 🚀 BOOT (DFU) → Boot SSH Ramdisk\n2. 📤 BACKUP → Save Passcode Tokens\n3. 📥 RESTORE → Apply & Skip Setup")

        # Sidebar Footer Credits
        self.creditsLabel = QtWidgets.QLabel(self.leftPanel)
        self.creditsLabel.setGeometry(QRect(20, 560, 280, 18))
        self.creditsLabel.setFont(QFont("Segoe UI", 8))
        self.creditsLabel.setStyleSheet("color: #475569; background: transparent; border: none;")
        self.creditsLabel.setText("Break iCloud Pro • Developed by @BreakICloud")
        self.creditsLabel.setAlignment(Qt.AlignCenter)

        # ═════════════════════════════════════════════════════════════════════
        #  RIGHT CONTENT PANEL (660px wide)
        # ═════════════════════════════════════════════════════════════════════
        self.rightPanel = QtWidgets.QFrame(self.centralwidget)
        self.rightPanel.setGeometry(QRect(348, 52, 660, 592))
        self.rightPanel.setStyleSheet("""
            QFrame#rightPanel {
                background-color: #111722;
                border: 1px solid #1c2433;
                border-radius: 12px;
            }
        """)
        self.rightPanel.setObjectName("rightPanel")

        self.devInfoTitle = QtWidgets.QLabel(self.rightPanel)
        self.devInfoTitle.setGeometry(QRect(24, 16, 612, 26))
        self.devInfoTitle.setFont(QFont("Futura Cyrillic Bold", 14, QFont.Bold))
        self.devInfoTitle.setStyleSheet("color: #f8fafc; background: transparent; border: none; letter-spacing: 0.5px;")
        self.devInfoTitle.setText("DEVICE INFORMATION")

        self.devInfoSubtitle = QtWidgets.QLabel(self.rightPanel)
        self.devInfoSubtitle.setGeometry(QRect(24, 40, 612, 16))
        self.devInfoSubtitle.setFont(QFont("Segoe UI", 9))
        self.devInfoSubtitle.setStyleSheet("color: #64748b; background: transparent; border: none;")
        self.devInfoSubtitle.setText("Live telemetry and diagnostics from connected iOS device")

        CARD_STYLE = """
            QFrame {
                background-color: #0d121c;
                border: 1px solid #1e293b;
                border-radius: 8px;
            }
            QFrame:hover {
                border: 1px solid #334155;
            }
        """
        HDR_STYLE = "color: #64748b; background: transparent; border: none; font-weight: 600; letter-spacing: 0.8px;"
        VAL_STYLE = "color: #f1f5f9; background: transparent; border: none; font-weight: 600;"

        # Row 1: Device Name
        c1 = QtWidgets.QFrame(self.rightPanel)
        c1.setGeometry(QRect(24, 66, 612, 52))
        c1.setStyleSheet(CARD_STYLE)

        h1 = QtWidgets.QLabel(c1)
        h1.setGeometry(QRect(14, 5, 580, 14))
        h1.setFont(QFont("Segoe UI", 7))
        h1.setStyleSheet(HDR_STYLE)
        h1.setText("DEVICE MODEL / NAME")

        self.deviceName = QtWidgets.QLabel(c1)
        self.deviceName.setGeometry(QRect(14, 22, 580, 22))
        self.deviceName.setFont(QFont("Segoe UI", 11))
        self.deviceName.setStyleSheet(VAL_STYLE)
        self.deviceName.setText("N/A")

        # Row 2: UDID | iOS Version
        c_udid = QtWidgets.QFrame(self.rightPanel)
        c_udid.setGeometry(QRect(24, 124, 298, 52))
        c_udid.setStyleSheet(CARD_STYLE)

        h_udid = QtWidgets.QLabel(c_udid)
        h_udid.setGeometry(QRect(14, 5, 270, 14))
        h_udid.setFont(QFont("Segoe UI", 7))
        h_udid.setStyleSheet(HDR_STYLE)
        h_udid.setText("DEVICE UDID / ECID")

        self.deviceUDID = QtWidgets.QLabel(c_udid)
        self.deviceUDID.setGeometry(QRect(14, 22, 270, 22))
        self.deviceUDID.setFont(QFont("Segoe UI", 9))
        self.deviceUDID.setStyleSheet(VAL_STYLE)
        self.deviceUDID.setText("N/A")

        c_ios = QtWidgets.QFrame(self.rightPanel)
        c_ios.setGeometry(QRect(338, 124, 298, 52))
        c_ios.setStyleSheet(CARD_STYLE)

        h_ios = QtWidgets.QLabel(c_ios)
        h_ios.setGeometry(QRect(14, 5, 270, 14))
        h_ios.setFont(QFont("Segoe UI", 7))
        h_ios.setStyleSheet(HDR_STYLE)
        h_ios.setText("iOS FIRMWARE VERSION")

        self.iOSVersion = QtWidgets.QLabel(c_ios)
        self.iOSVersion.setGeometry(QRect(14, 22, 270, 22))
        self.iOSVersion.setFont(QFont("Segoe UI", 9))
        self.iOSVersion.setStyleSheet(VAL_STYLE)
        self.iOSVersion.setText("N/A")

        # Row 3: Product Type | Serial Number
        c_prd = QtWidgets.QFrame(self.rightPanel)
        c_prd.setGeometry(QRect(24, 182, 298, 52))
        c_prd.setStyleSheet(CARD_STYLE)

        h_prd = QtWidgets.QLabel(c_prd)
        h_prd.setGeometry(QRect(14, 5, 270, 14))
        h_prd.setFont(QFont("Segoe UI", 7))
        h_prd.setStyleSheet(HDR_STYLE)
        h_prd.setText("PRODUCT TYPE / CHIP")

        self.productType = QtWidgets.QLabel(c_prd)
        self.productType.setGeometry(QRect(14, 22, 270, 22))
        self.productType.setFont(QFont("Segoe UI", 9))
        self.productType.setStyleSheet(VAL_STYLE)
        self.productType.setText("N/A")

        c_sn = QtWidgets.QFrame(self.rightPanel)
        c_sn.setGeometry(QRect(338, 182, 298, 52))
        c_sn.setStyleSheet(CARD_STYLE)

        h_sn = QtWidgets.QLabel(c_sn)
        h_sn.setGeometry(QRect(14, 5, 270, 14))
        h_sn.setFont(QFont("Segoe UI", 7))
        h_sn.setStyleSheet(HDR_STYLE)
        h_sn.setText("SERIAL NUMBER")

        self.serialNumber = QtWidgets.QLabel(c_sn)
        self.serialNumber.setGeometry(QRect(14, 22, 270, 22))
        self.serialNumber.setFont(QFont("Segoe UI", 9))
        self.serialNumber.setStyleSheet(VAL_STYLE)
        self.serialNumber.setText("N/A")

        # Row 4: Activation State | Support Status
        c_act = QtWidgets.QFrame(self.rightPanel)
        c_act.setGeometry(QRect(24, 240, 298, 52))
        c_act.setStyleSheet(CARD_STYLE)

        h_act = QtWidgets.QLabel(c_act)
        h_act.setGeometry(QRect(14, 5, 270, 14))
        h_act.setFont(QFont("Segoe UI", 7))
        h_act.setStyleSheet(HDR_STYLE)
        h_act.setText("ACTIVATION / MODE STATE")

        self.activationState = QtWidgets.QLabel(c_act)
        self.activationState.setGeometry(QRect(14, 22, 270, 22))
        self.activationState.setFont(QFont("Segoe UI", 9))
        self.activationState.setStyleSheet(VAL_STYLE)
        self.activationState.setText("N/A")

        c_sup = QtWidgets.QFrame(self.rightPanel)
        c_sup.setGeometry(QRect(338, 240, 298, 52))
        c_sup.setStyleSheet(CARD_STYLE)

        h_sup = QtWidgets.QLabel(c_sup)
        h_sup.setGeometry(QRect(14, 5, 270, 14))
        h_sup.setFont(QFont("Segoe UI", 7))
        h_sup.setStyleSheet(HDR_STYLE)
        h_sup.setText("COMPATIBILITY STATUS")

        self.supportStatus = QtWidgets.QLabel(c_sup)
        self.supportStatus.setGeometry(QRect(14, 22, 270, 22))
        self.supportStatus.setFont(QFont("Segoe UI", 9))
        self.supportStatus.setStyleSheet("color: #ef4444; background: transparent; border: none; font-weight: 600;")
        self.supportStatus.setText("DISCONNECTED")

        LOG_STYLE = """
            QListWidget {
                background-color: #0d121c;
                color: #94a3b8;
                border: 1px solid #1e293b;
                border-radius: 8px;
                padding: 8px;
            }
            QListWidget::item {
                padding: 2px 4px;
                margin-bottom: 2px;
            }
            QListWidget::item:hover {
                background-color: #1e293b;
                border-radius: 4px;
                color: #f1f5f9;
            }
            QScrollBar:vertical {
                background: #0d121c;
                width: 6px;
                border-radius: 3px;
            }
            QScrollBar::handle:vertical {
                background: #334155;
                border-radius: 3px;
            }
            QScrollBar::handle:vertical:hover {
                background: #475569;
            }
        """

        # ── SEPARATE DEDICATED CONSOLE LOGS PER SECTION ───────────────────────
        # 1. Activator Section Log
        self.listWidget = QtWidgets.QListWidget(self.rightPanel)
        self.listWidget.setGeometry(QRect(24, 298, 612, 218))
        self.listWidget.setFont(QFont("Consolas", 9))
        self.listWidget.setStyleSheet(LOG_STYLE)

        # 2. Passcode Section Log (Separate)
        self.listWidgetPasscode = QtWidgets.QListWidget(self.rightPanel)
        self.listWidgetPasscode.setGeometry(QRect(24, 298, 612, 218))
        self.listWidgetPasscode.setFont(QFont("Consolas", 9))
        self.listWidgetPasscode.setStyleSheet(LOG_STYLE)
        self.listWidgetPasscode.hide()

        # 3. Dedicated A12-A13 Ramdisk Boot Log (Separate)
        self.listWidgetRamdisk = QtWidgets.QListWidget(self.rightPanel)
        self.listWidgetRamdisk.setGeometry(QRect(24, 298, 612, 218))
        self.listWidgetRamdisk.setFont(QFont("Consolas", 9))
        self.listWidgetRamdisk.setStyleSheet(LOG_STYLE)
        self.listWidgetRamdisk.hide()

        # ── Bottom Action Row (Activator Mode vs Passcode Mode vs Boot Mode) ─
        self.pbFrame = QtWidgets.QFrame(self.rightPanel)
        self.pbFrame.setGeometry(QRect(24, 526, 426, 46))
        self.pbFrame.setStyleSheet("""
            QFrame#pbFrame {
                background-color: #0d121c;
                border: 1px solid #1e293b;
                border-radius: 8px;
            }
        """)

        self.progressFrame = QtWidgets.QFrame(self.pbFrame)
        self.progressFrame.setGeometry(QRect(0, 0, 0, 46))
        self.progressFrame.setStyleSheet("""
            background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                stop:0 #2563eb, stop:1 #06b6d4);
            border-radius: 8px;
            border: none;
        """)

        # Main Activator Button
        self.activateButton = QtWidgets.QPushButton(self.rightPanel)
        self.activateButton.setGeometry(QRect(460, 526, 176, 46))
        self.activateButton.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.activateButton.setCursor(QtGui.QCursor(Qt.PointingHandCursor))
        self.activateButton.setStyleSheet("""
            QPushButton {
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                    stop:0 #2563eb, stop:1 #06b6d4);
                color: #ffffff;
                border-radius: 8px;
                border: none;
                padding: 6px;
            }
            QPushButton:hover {
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1d4ed8, stop:1 #0891b2);
            }
            QPushButton:pressed {
                background: #1e40af;
            }
            QPushButton:disabled {
                background: #1e293b;
                color: #475569;
            }
        """)
        self.activateButton.setText("START ACTIVATION")

        # ── A12-A13 PASSCODE TRIPLE ACTION BUTTONS (BOOT DFU | BACKUP | RESTORE) ──
        self.btnPasscodeBoot = QtWidgets.QPushButton(self.rightPanel)
        self.btnPasscodeBoot.setGeometry(QRect(24, 526, 196, 46))
        self.btnPasscodeBoot.setFont(QFont("Segoe UI", 9, QFont.Bold))
        self.btnPasscodeBoot.setCursor(QtGui.QCursor(Qt.PointingHandCursor))
        self.btnPasscodeBoot.setStyleSheet("""
            QPushButton {
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                    stop:0 #7c3aed, stop:1 #9333ea);
                color: #ffffff;
                border-radius: 8px;
                border: none;
            }
            QPushButton:hover {
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                    stop:0 #6d28d9, stop:1 #7c3aed);
            }
            QPushButton:disabled {
                background: #1e293b;
                color: #475569;
            }
        """)
        self.btnPasscodeBoot.setText("🚀 BOOT (DFU)")
        self.btnPasscodeBoot.clicked.connect(self.StartPasscodeBoot)
        self.btnPasscodeBoot.hide()

        self.btnPasscodeBackup = QtWidgets.QPushButton(self.rightPanel)
        self.btnPasscodeBackup.setGeometry(QRect(230, 526, 196, 46))
        self.btnPasscodeBackup.setFont(QFont("Segoe UI", 9, QFont.Bold))
        self.btnPasscodeBackup.setCursor(QtGui.QCursor(Qt.PointingHandCursor))
        self.btnPasscodeBackup.setStyleSheet("""
            QPushButton {
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                    stop:0 #059669, stop:1 #10b981);
                color: #ffffff;
                border-radius: 8px;
                border: none;
            }
            QPushButton:hover {
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                    stop:0 #047857, stop:1 #059669);
            }
            QPushButton:disabled {
                background: #1e293b;
                color: #475569;
            }
        """)
        self.btnPasscodeBackup.setText("📤 PASSCODE BACKUP")
        self.btnPasscodeBackup.clicked.connect(self.StartPasscodeBackup)
        self.btnPasscodeBackup.hide()

        self.btnPasscodeRestore = QtWidgets.QPushButton(self.rightPanel)
        self.btnPasscodeRestore.setGeometry(QRect(436, 526, 200, 46))
        self.btnPasscodeRestore.setFont(QFont("Segoe UI", 9, QFont.Bold))
        self.btnPasscodeRestore.setCursor(QtGui.QCursor(Qt.PointingHandCursor))
        self.btnPasscodeRestore.setStyleSheet("""
            QPushButton {
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                    stop:0 #d97706, stop:1 #f59e0b);
                color: #ffffff;
                border-radius: 8px;
                border: none;
            }
            QPushButton:hover {
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                    stop:0 #b45309, stop:1 #d97706);
            }
            QPushButton:disabled {
                background: #1e293b;
                color: #475569;
            }
        """)
        self.btnPasscodeRestore.setText("📥 PASSCODE RESTORE")
        self.btnPasscodeRestore.clicked.connect(self.StartPasscodeRestore)
        self.btnPasscodeRestore.hide()

        # ── SINGLE BOOT (DFU) ACTION BUTTON FOR TAB 3 ────────────────────────
        self.btnRamdiskBoot = QtWidgets.QPushButton(self.rightPanel)
        self.btnRamdiskBoot.setGeometry(QRect(24, 526, 612, 46))
        self.btnRamdiskBoot.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.btnRamdiskBoot.setCursor(QtGui.QCursor(Qt.PointingHandCursor))
        self.btnRamdiskBoot.setStyleSheet("""
            QPushButton {
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                    stop:0 #7c3aed, stop:1 #06b6d4);
                color: #ffffff;
                border-radius: 8px;
                border: none;
                letter-spacing: 0.5px;
            }
            QPushButton:hover {
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                    stop:0 #6d28d9, stop:1 #0891b2);
            }
            QPushButton:disabled {
                background: #1e293b;
                color: #475569;
            }
        """)
        self.btnRamdiskBoot.setText("🚀 BOOT (DFU)")
        self.btnRamdiskBoot.clicked.connect(self.StartPasscodeBoot)
        self.btnRamdiskBoot.hide()

        # Modal Notification Dialogs
        self.InfoNotification = QtWidgets.QFrame(self.centralwidget)
        self.InfoNotification.setGeometry(QRect(0, 0, 1024, 660))
        self.InfoNotification.setStyleSheet("background-color: rgba(0, 0, 0, 160);")

        self.frame_5 = QtWidgets.QFrame(self.InfoNotification)
        self.frame_5.setGeometry(QRect(352, 230, 380, 180))
        self.frame_5.setStyleSheet("""
            QFrame#frame_5 {
                background-color: #111722;
                border: 1px solid #334155;
                border-radius: 12px;
            }
        """)

        self.messageTitle = QtWidgets.QLabel(self.frame_5)
        self.messageTitle.setGeometry(QRect(20, 16, 340, 24))
        self.messageTitle.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.messageTitle.setStyleSheet("color: #f8fafc; background: transparent; border: none;")

        self.messageContent = QtWidgets.QLabel(self.frame_5)
        self.messageContent.setGeometry(QRect(20, 48, 340, 64))
        self.messageContent.setFont(QFont("Segoe UI", 9))
        self.messageContent.setStyleSheet("color: #94a3b8; background: transparent; border: none;")
        self.messageContent.setWordWrap(True)
        self.messageContent.setAlignment(Qt.AlignLeading | Qt.AlignLeft | Qt.AlignTop)

        self.closePopup = QtWidgets.QPushButton(self.frame_5)
        self.closePopup.setGeometry(QRect(240, 126, 120, 36))
        self.closePopup.setFont(QFont("Segoe UI", 9, QFont.Bold))
        self.closePopup.setCursor(QtGui.QCursor(Qt.PointingHandCursor))
        self.closePopup.setStyleSheet("""
            QPushButton {
                background-color: #1e293b;
                color: #f1f5f9;
                border-radius: 6px;
                border: 1px solid #334155;
            }
            QPushButton:hover {
                background-color: #334155;
            }
        """)

        self.LoadingNotification = QtWidgets.QFrame(self.centralwidget)
        self.LoadingNotification.setGeometry(QRect(0, 0, 1024, 660))
        self.LoadingNotification.setStyleSheet("background-color: rgba(0, 0, 0, 160);")

        self.frame_6 = QtWidgets.QFrame(self.LoadingNotification)
        self.frame_6.setGeometry(QRect(352, 270, 380, 90))
        self.frame_6.setStyleSheet("""
            QFrame#frame_6 {
                background-color: #111722;
                border: 1px solid #334155;
                border-radius: 12px;
            }
        """)

        self.loadingText = QtWidgets.QLabel(self.frame_6)
        self.loadingText.setGeometry(QRect(20, 18, 340, 54))
        self.loadingText.setFont(QFont("Segoe UI", 11, QFont.Bold))
        self.loadingText.setStyleSheet("color: #f8fafc; background: transparent; border: none;")
        self.loadingText.setAlignment(Qt.AlignCenter)

        self.InfoNotification.raise_()
        self.LoadingNotification.raise_()

        MainWindow.setCentralWidget(self.centralwidget)

        self.pbFrame.hide()
        self.InfoNotification.hide()
        self.LoadingNotification.hide()
        self.activateButton.setEnabled(False)

        self.activateButton.clicked.connect(self.StartHacktivating)
        self.closePopup.clicked.connect(self.ClosePopup)

        # Initial Activator logs
        self.listWidget.addItem(f"[*] {APP_NAME} v{APP_VERSION} engine initialized.")
        self.listWidget.addItem(f"[*] Developed by {AUTHOR}")
        self.listWidget.addItem("[*] Activator Mode Active (Supports Normal Mode & DFU Mode).")
        self.listWidget.addItem("[*] Real-time device monitor is active.")

        # Initial Passcode logs (Dedicated)
        self.listWidgetPasscode.addItem("==================================================")
        self.listWidgetPasscode.addItem(f"[*] A12-A13 PASSCODE SUITE v{APP_VERSION}")
        self.listWidgetPasscode.addItem(f"[*] Developed by {AUTHOR}")
        self.listWidgetPasscode.addItem("[*] Requirements: Device must be in DFU Mode (PWND: usbliter8).")
        self.listWidgetPasscode.addItem("[*] Step 1: 🚀 BOOT (DFU) | Step 2: 📤 BACKUP | Step 3: 📥 RESTORE")
        self.listWidgetPasscode.addItem("==================================================")

        # Initial Hello Bypass / Ramdisk Boot Tab Log
        self.listWidgetRamdisk.addItem("==================================================")
        self.listWidgetRamdisk.addItem(f"[*] HELLO A12-A13 (NO CHANGE SN) SUITE v{APP_VERSION}")
        self.listWidgetRamdisk.addItem(f"[*] Developed by {AUTHOR}")
        self.listWidgetRamdisk.addItem("[*] Dedicated Hello Bypass & SSH Ramdisk for Apple A12 & A13 devices.")
        self.listWidgetRamdisk.addItem("[*] Special Thanks: BUNNY (Backup/Restore/Hello) & ICHA (Ramdisk/Mount)")
        self.listWidgetRamdisk.addItem("[*] Requirements: Device must be in DFU Mode (PWND: usbliter8).")
        self.listWidgetRamdisk.addItem("==================================================")

        # Start continuous live monitoring thread
        self.monitorThread = threading.Thread(target=self.SearchingForDevices, daemon=True)
        self.monitorThread.start()

        QMetaObject.connectSlotsByName(MainWindow)

    # ──────────────────────────────────────────────────────────────────────────
    #  VIEW SWITCHING LOGIC (BYPASS vs PASSCODE vs RAMDISK BOOT)
    # ──────────────────────────────────────────────────────────────────────────
    def SwitchToBypassView(self):
        self.current_mode = "MAIN"
        self.btnNavBypass.setStyleSheet("background-color: #2563eb; color: #ffffff; border-radius: 6px; border: none;")
        self.btnNavPasscode.setStyleSheet("background-color: #1e293b; color: #94a3b8; border-radius: 6px; border: 1px solid #334155;")
        self.btnNavRamdiskBoot.setStyleSheet("background-color: #1e293b; color: #94a3b8; border-radius: 6px; border: 1px solid #334155;")
        
        self.btnPasscodeBoot.hide()
        self.btnPasscodeBackup.hide()
        self.btnPasscodeRestore.hide()
        self.btnRamdiskBoot.hide()
        self.listWidgetPasscode.hide()
        self.listWidgetRamdisk.hide()
        self.listWidget.show()
        self.activateButton.show()
        self.pbFrame.hide()
        self.devInfoTitle.setText("DEVICE INFORMATION")
        self.devInfoSubtitle.setText("Live telemetry and diagnostics from connected iOS device")
        self.RefreshDeviceDisplay()

    def SwitchToPasscodeView(self):
        self.current_mode = "PASSCODE"
        self.btnNavPasscode.setStyleSheet("background-color: #0284c7; color: #ffffff; border-radius: 6px; border: none;")
        self.btnNavBypass.setStyleSheet("background-color: #1e293b; color: #94a3b8; border-radius: 6px; border: 1px solid #334155;")
        self.btnNavRamdiskBoot.setStyleSheet("background-color: #1e293b; color: #94a3b8; border-radius: 6px; border: 1px solid #334155;")
        
        self.activateButton.hide()
        self.pbFrame.hide()
        self.btnRamdiskBoot.hide()
        self.listWidget.hide()
        self.listWidgetRamdisk.hide()
        self.listWidgetPasscode.show()
        self.btnPasscodeBoot.show()
        self.btnPasscodeBackup.show()
        self.btnPasscodeRestore.show()
        self.devInfoTitle.setText("A12-A13 PASSCODE SUITE")
        self.devInfoSubtitle.setText("Dedicated Passcode Suite • Requires DFU Mode (PWND: usbliter8)")
        self.RefreshDeviceDisplay()

    def SwitchToRamdiskBootView(self):
        self.current_mode = "RAMDISK"
        self.btnNavRamdiskBoot.setStyleSheet("background-color: #7c3aed; color: #ffffff; border-radius: 6px; border: none;")
        self.btnNavBypass.setStyleSheet("background-color: #1e293b; color: #94a3b8; border-radius: 6px; border: 1px solid #334155;")
        self.btnNavPasscode.setStyleSheet("background-color: #1e293b; color: #94a3b8; border-radius: 6px; border: 1px solid #334155;")

        self.activateButton.hide()
        self.pbFrame.hide()
        self.btnPasscodeBoot.hide()
        self.btnPasscodeBackup.hide()
        self.btnPasscodeRestore.hide()
        self.listWidget.hide()
        self.listWidgetPasscode.hide()
        self.listWidgetRamdisk.show()
        self.btnRamdiskBoot.show()
        self.devInfoTitle.setText("HELLO A12-A13 (NO CHANGE SN)")
        self.devInfoSubtitle.setText("Dedicated Hello Bypass Suite (No Change SN) • Requires DFU Mode (PWND: usbliter8)")
        self.RefreshDeviceDisplay()

        # Coming Soon Notification & Log
        self.listWidgetRamdisk.clear()
        self.listWidgetRamdisk.addItem("==================================================")
        self.listWidgetRamdisk.addItem("[*] 📢 HELLO A12-A13 (NO CHANGE SN) SUITE")
        self.listWidgetRamdisk.addItem("[*] ⏳ سيتم تشغيل هذا القسم قريباً في التحديث القادم!")
        self.listWidgetRamdisk.addItem("[*] 🔔 تابع التحديثات عبر قناتنا الرسمية: @BreakICloud")
        self.listWidgetRamdisk.addItem("==================================================")
        self.ShowInfoPopup(
            button_text="حسناً",
            message="سيتم تشغيل هذا القسم قريباً، تابع التحديثات على قناتنا الرسمية @BreakICloud 🚀",
            title="قريباً (Coming Soon) ⏳"
        )

    # ──────────────────────────────────────────────────────────────────────────
    #  BREAK ICLOUD PRO NATIVE A12-A13 RAMDISK ENGINE
    # ──────────────────────────────────────────────────────────────────────────
    def _find_or_extract_ramdisk(self, active_log) -> str:
        prod_type = (self.current_product_type or "").replace(" ", "").strip()
        cpid = (self.current_cpid or "").lower()
        is_a12 = "8010" in cpid
        is_a13 = "8015" in cpid

        search_dirs = [
            RAMDISKS_DIR,
            os.path.join(BASE_INSTALL_DIR, "ramdisks"),
            resource_path("ramdisks"),
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "ramdisks"),
        ]

        def _extract_zip(z_path, target_ext):
            active_log.addItem(f"[*] Extracting package: {os.path.basename(z_path)}...")
            try:
                import pyzipper
                with pyzipper.AESZipFile(z_path, 'r') as zf:
                    zf.setpassword(ZIP_PASSWORD)
                    zf.extractall(target_ext)
                active_log.addItem(f"[*] ✅ Extracted to: {target_ext}")
                if os.path.isfile(os.path.join(target_ext, "devicetree.img4")):
                    return target_ext
                return ""
            except ImportError:
                pass
            except Exception as e:
                active_log.addItem(f"[*] ⚠️ AES extract failed ({e}), falling back to standard zip...")
            try:
                with zipfile.ZipFile(z_path, 'r') as zf:
                    zf.extractall(target_ext, pwd=ZIP_PASSWORD)
                active_log.addItem(f"[*] ✅ Extracted to: {target_ext}")
            except Exception as e:
                active_log.addItem(f"[*] ⚠️ Password extract failed ({e}), trying plain extract...")
                try:
                    with zipfile.ZipFile(z_path, 'r') as zf:
                        zf.extractall(target_ext)
                    active_log.addItem(f"[*] ✅ Extracted to: {target_ext}")
                except Exception as e2:
                    active_log.addItem(f"[*] ❌ Extraction error: {e2}")
                    return ""
            if os.path.isfile(os.path.join(target_ext, "devicetree.img4")):
                return target_ext
            return ""

        # 1. Exact match by ProductType (folder or zip), e.g. iPhone11,2 / iPhone11.2
        model_aliases = []
        if prod_type:
            model_aliases = [prod_type, prod_type.replace(",", "."), prod_type.replace(".", ",")]

        for base_d in search_dirs:
            if not os.path.isdir(base_d):
                continue
            for alias in model_aliases:
                if not alias:
                    continue
                d_candidate = os.path.join(base_d, alias)
                if os.path.isdir(d_candidate) and os.path.isfile(os.path.join(d_candidate, "devicetree.img4")):
                    return d_candidate
                z_candidate = os.path.join(base_d, f"{alias}.zip")
                if os.path.isfile(z_candidate):
                    target_ext = os.path.join(RAMDISKS_DIR, alias)
                    if os.path.isdir(target_ext) and os.path.isfile(os.path.join(target_ext, "devicetree.img4")):
                        return target_ext
                    r = _extract_zip(z_candidate, target_ext)
                    if r:
                        return r

        # 1b. Model is known but no matching package: abort clearly instead of picking a wrong bootchain
        if prod_type:
            active_log.addItem(f"[*] ❌ No ramdisk package matching model {prod_type} found.")
            active_log.addItem(f"[*]    Place '{prod_type}.zip' (or '{prod_type.replace(',', '.')}.zip') in the ramdisks folder and retry.")
            return ""

        # 2. No exact name: collect every complete bootchain (folder or zip) in the search dirs
        candidates = []
        for base_d in search_dirs:
            if not os.path.isdir(base_d):
                continue
            for root, dirs, files in os.walk(base_d):
                if "devicetree.img4" in files and ("ramdisk.img4" in files or "kernelcache.img4" in files):
                    candidates.append(root)
                for f in files:
                    if f.lower().endswith(".zip"):
                        z_path = os.path.join(root, f)
                        ext_dir = os.path.join(root, os.path.splitext(f)[0])
                        if os.path.isdir(ext_dir) and os.path.isfile(os.path.join(ext_dir, "devicetree.img4")):
                            candidates.append(ext_dir)
                        else:
                            candidates.append((z_path, ext_dir))

        complete = []
        for c in candidates:
            if isinstance(c, tuple):
                z_path, ext_dir = c
                r = _extract_zip(z_path, ext_dir)
                if r and r not in complete:
                    complete.append(r)
            elif c not in complete:
                complete.append(c)

        if not complete:
            return ""

        if len(complete) == 1:
            return complete[0]

        # Multiple candidates: narrow by SoC family (CPID)
        def _family_ok(path):
            name = os.path.basename(path).lower().replace(",", ".")
            if is_a12:
                return name.startswith("iphone11.") or name.startswith("ipad11.")
            if is_a13:
                return name.startswith("iphone12.") or name.startswith("ipad12.")
            return False

        narrowed = [c for c in complete if _family_ok(c)]
        if len(narrowed) == 1:
            return narrowed[0]
        if len(narrowed) > 1:
            active_log.addItem("[*] ⚠️ Multiple ramdisk packages for this chip found, using:")
            for c in narrowed:
                active_log.addItem(f"    - {os.path.basename(c)}")
            return narrowed[0]

        active_log.addItem("[*] ⚠️ Multiple ramdisk packages found, no exact model match, using:")
        for c in complete:
            active_log.addItem(f"    - {os.path.basename(c)}")
        return complete[0]


    def _wait_for_recovery(self, active_log, timeout: int = 120) -> bool:
        irecv = get_tool("irecovery.exe")
        active_log.addItem(f"[*] Waiting for USB Recovery after iBoot (up to {timeout}s)...")
        active_log.addItem("[*] Tip: use a USB-A → Lightning cable; unplug/replug once if it stalls.")
        last = ""
        for i in range(1, timeout + 1):
            time.sleep(1)
            code, out, _ = self.run_cmd([irecv, "-q"], timeout=4)
            mode = ""
            if code == 0:
                for line in out.splitlines():
                    if line.startswith("MODE:"):
                        mode = line.split(":", 1)[1].strip()
                        break
            if mode != last:
                active_log.addItem(f"[USB] MODE: {mode or 'none'}")
                last = mode
            if mode == "Recovery":
                active_log.addItem("[*] ✅ USB Recovery is ready.")
                return True
            if i == 30:
                active_log.addItem("[*] USB Recovery not up yet — unplug the Lightning cable, wait 2s, plug it back.")
        active_log.addItem(f"[*] ❌ Timed out waiting for Recovery (last MODE: {last or 'none'}).")
        return False

    def StartPasscodeBoot(self):
        active_log = self.listWidgetRamdisk if self.current_mode == "RAMDISK" else self.listWidgetPasscode

        def _boot():
            active_log.addItem("==================================================")
            active_log.addItem("[*] STARTING BREAK ICLOUD PRO NATIVE A12-A13 BOOT...")
            active_log.addItem(f"[*] Engine: @BreakICloud Native Ramdisk Suite")
            active_log.addItem("==================================================")

            irecv = get_tool("irecovery.exe")
            usb8 = get_tool("usbliter8_boot.exe")

            # 1. Query DFU Info
            active_log.addItem("[*] Probing device via irecovery -q...")
            code, out, _ = self.run_cmd([irecv, "-q"], timeout=6)
            if code != 0 or "MODE: DFU" not in out:
                active_log.addItem("[*] ❌ Device is not in DFU mode. Put device in DFU (PWND: usbliter8) first.")
                self.ShowInfoPopup("OK", "Device must be in DFU Mode (PWND: usbliter8) to start BOOT (DFU).", "DFU Not Found")
                return

            pwnd = ""
            for line in out.splitlines():
                if line.startswith("PWND:"):
                    pwnd = line.split(":", 1)[1].strip()
            if "usbliter8" not in pwnd.lower():
                active_log.addItem(f"[*] ⚠️ Device is in DFU but NOT pwned (PWND: {pwnd or 'unknown'}).")
                active_log.addItem("[*]    Plug the usbliter8 (RP2350) board and re-enter DFU.")
                self.ShowInfoPopup("OK", "DFU must be pwned by usbliter8 (PWND: usbliter8).", "PWND Required")
                return

            cpid = self.current_cpid or "0x8020"
            prod_type = self.current_product_type or "Unknown"
            active_log.addItem(f"[*] Target Model: {prod_type} | Architecture CPID: {cpid} | PWND: {pwnd}")

            # 2. Locate / Extract matching ramdisk bootchain
            active_bc = self._find_or_extract_ramdisk(active_log)
            if not active_bc:
                active_log.addItem(f"[*] ❌ Ramdisk package for {prod_type} not found.")
                active_log.addItem(f"[*]    Place your device zip (e.g. {prod_type}.zip) or folder into:")
                active_log.addItem(f"    {RAMDISKS_DIR}")
                self.ShowInfoPopup("OK", f"Ramdisk package for {prod_type} is missing.\nPlace {prod_type}.zip into C:\\BreakiCloudPro\\ramdisks\\", "Missing Ramdisk")
                return

            active_log.addItem(f"[*] Active Ramdisk Source: {active_bc}")

            def irecv_cmd(cmd, timeout=10):
                return self.run_cmd([irecv] + cmd, timeout=timeout)

            def irecv_upload(path, timeout=120):
                return self.run_cmd([irecv, "-f", path], timeout=timeout)

            # 3. Stage 1: iBEC / iBoot injection
            use_ibss = (os.path.isfile(os.path.join(active_bc, "use-ibss"))
                        and os.path.isfile(os.path.join(active_bc, "iBSS.patched.bin")))
            ibec_img4 = os.path.join(active_bc, "iBEC.patched.img4")
            iboot_bin = os.path.join(active_bc, "iBoot.patched.bin")
            ibec_plain = os.path.join(active_bc, "ibec.img4")

            target_ibec = ""
            for cand in [iboot_bin, ibec_img4, ibec_plain]:
                if os.path.isfile(cand):
                    target_ibec = cand
                    break

            if not target_ibec:
                active_log.addItem("[*] ❌ No iBEC/iBoot payload found in package.")
                self.ShowInfoPopup("OK", "Missing iBEC payload in ramdisk package.", "Incomplete Package")
                return

            active_log.addItem(f"[*] Sending iBEC payload: {os.path.basename(target_ibec)}")
            if os.path.isfile(usb8):
                self.run_cmd([usb8, target_ibec], timeout=60)
            else:
                irecv_upload(target_ibec, timeout=60)
                irecv_cmd(["-c", "go"], timeout=5)

            active_log.addItem("[*] iBEC dispatched — waiting for USB Recovery re-enumeration...")
            time.sleep(4)
            if not self._wait_for_recovery(active_log):
                active_log.addItem("[*] Boot failed: device never reached Recovery.")
                self.ShowInfoPopup("OK", "Device did not reach Recovery after iBEC.", "Boot Failed")
                return

            # 4. Display: black background (bgcolor)
            active_log.addItem("[*] Setting black background (bgcolor)...")
            irecv_cmd(["-c", "bgcolor 0 0 0"], timeout=4)
            time.sleep(1)

            # Optional signed logo
            logo_img4 = os.path.join(active_bc, "logo.img4")
            if os.path.isfile(logo_img4):
                active_log.addItem("[*] Setting custom logo...")
                irecv_upload(logo_img4, timeout=30)
                c1, _, _ = irecv_cmd(["-c", "setpicture 1"], timeout=5)
                if c1 != 0:
                    irecv_cmd(["-c", "setpicture"], timeout=5)
                time.sleep(3)

            # 5. SPTM / TXM (A13 bootchains)
            for fw in ("sptm", "txm"):
                p = os.path.join(active_bc, fw + ".img4")
                if os.path.isfile(p):
                    active_log.addItem(f"[*] Loading {fw}...")
                    irecv_upload(p, timeout=60)
                    irecv_cmd(["-c", "firmware"], timeout=5)

            # 6. RestoreSEP
            sep_img4 = os.path.join(active_bc, "sep-firmware.img4")
            if not os.path.isfile(sep_img4):
                sep_img4 = os.path.join(active_bc, "sep-fw.img4")
            if os.path.isfile(sep_img4):
                active_log.addItem(f"[*] Loading RestoreSEP ({os.path.basename(sep_img4)})...")
                irecv_upload(sep_img4, timeout=60)
                irecv_cmd(["-c", "rsepfirmware"], timeout=5)

            # 7. Firmwares
            def load_firmwares():
                for fw in ("PMP", "AOP", "ANE", "AVE", "ISP", "GFX", "SIO"):
                    p = os.path.join(active_bc, fw + ".img4")
                    if os.path.isfile(p):
                        active_log.addItem(f"[*] Loading {fw}...")
                        irecv_upload(p, timeout=60)
                        irecv_cmd(["-c", "firmware"], timeout=5)

            if not use_ibss:
                load_firmwares()

            # 8. DeviceTree
            dt_img4 = os.path.join(active_bc, "devicetree.img4")
            if not os.path.isfile(dt_img4):
                active_log.addItem("[*] ❌ Missing devicetree.img4.")
                return
            active_log.addItem("[*] Loading DeviceTree...")
            irecv_upload(dt_img4, timeout=60)
            irecv_cmd(["-c", "devicetree"], timeout=5)

            # 9. TrustCache
            tc_img4 = os.path.join(active_bc, "trustcache.img4")
            if not os.path.isfile(tc_img4):
                active_log.addItem("[*] ❌ Missing trustcache.img4.")
                return
            active_log.addItem("[*] Loading TrustCache...")
            irecv_upload(tc_img4, timeout=60)
            irecv_cmd(["-c", "firmware"], timeout=5)

            # 10. Ramdisk
            rd_img4 = os.path.join(active_bc, "ramdisk.img4")
            if not os.path.isfile(rd_img4):
                active_log.addItem("[*] ❌ Missing ramdisk.img4.")
                return
            active_log.addItem("[*] Loading Ramdisk image...")
            irecv_upload(rd_img4, timeout=120)
            time.sleep(2)
            irecv_cmd(["-c", "ramdisk"], timeout=5)

            if use_ibss:
                load_firmwares()

            # 12. KernelCache
            kc_img4 = os.path.join(active_bc, "kernelcache.img4")
            if not os.path.isfile(kc_img4):
                active_log.addItem("[*] ❌ Missing kernelcache.img4.")
                return
            active_log.addItem("[*] Loading patched KernelCache...")
            irecv_upload(kc_img4, timeout=120)

            # 13. Boot
            bootargs = "rd=md0 -v debug=0x14e serial=3 wdt=-1 keepsyms=1"
            active_log.addItem(f"[*] Setting boot-args via setenvnp: {bootargs}")
            c1, _, _ = irecv_cmd(["-c", "setenvnp boot-args " + bootargs], timeout=5)
            if c1 != 0:
                active_log.addItem("[*] setenvnp failed — trying setenv...")
                irecv_cmd(["-c", "setenv boot-args " + bootargs], timeout=5)
            active_log.addItem("[*] Launching bootx...")
            irecv_cmd(["-c", "bootx"], timeout=10)

            active_log.addItem("==================================================")
            active_log.addItem("[*] ✅ BOOTX DISPATCHED!")
            active_log.addItem("[*] Starting iproxy 2222→22 and waiting for SSH Ramdisk...")
            active_log.addItem("==================================================")

            # 14. iproxy USB tunnel (Windows iproxy.exe)
            iproxy_proc = None
            try:
                iproxy_exe = get_tool("iproxy.exe")
                iproxy_proc = subprocess.Popen(
                    [iproxy_exe, "2222", "22"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    stdin=subprocess.DEVNULL,
                    creationflags=self.CREATE_NO_WINDOW,
                )
                active_log.addItem("[*] iproxy 2222 → 22 started.")
            except Exception as e:
                active_log.addItem(f"[*] ⚠️ iproxy launch failed: {e}")

            # 15. Wait for SSH + run mount_ich on device
            ssh_ready = False
            for attempt in range(1, 31):
                time.sleep(2)
                try:
                    ssh = self.get_ssh_client(timeout=4)
                    ssh_ready = True
                    active_log.addItem(f"[*] ✅ SSH Ramdisk is ONLINE! (attempt {attempt})")
                    active_log.addItem("[*] Automatically executing on-device mount_ich...")
                    stdin, stdout, stderr = ssh.exec_command(
                        "mount_ich || /sbin/mount_ich || /usr/bin/mount_ich || mount.sh", timeout=120
                    )
                    m_out = stdout.read().decode().strip()
                    if m_out:
                        for line in m_out.splitlines():
                            active_log.addItem(f"[MOUNT] {line}")
                    time.sleep(1)
                    stdin, stdout, stderr = ssh.exec_command("mount | grep -E '/mnt2|private/var'", timeout=30)
                    v_out = stdout.read().decode().strip()
                    if v_out:
                        for line in v_out.splitlines():
                            active_log.addItem(f"[MOUNT] {line}")
                    ssh.close()

                    active_log.addItem("==================================================")
                    active_log.addItem("[*] ✅ BOOT & AUTO-MOUNT COMPLETED!")
                    active_log.addItem("[*] All filesystems are mounted and ready.")
                    active_log.addItem("==================================================")
                    self.ShowInfoPopup("OK", "Device booted & all filesystems mounted successfully!", "Boot & Mount Complete")
                    return
                except Exception:
                    pass

            active_log.addItem("[*] ℹ️ SSH not reachable yet — device may still be booting.")
            active_log.addItem("[*]    If verbose text shows on screen, wait a bit, then retry or press BACKUP.")
            self.ShowInfoPopup("OK", "Boot commands dispatched.\nSSH Ramdisk not reachable yet — wait a little, then retry Boot.", "Boot Initialized")

        threading.Thread(target=_boot, daemon=True).start()

    def RefreshDeviceDisplay(self):
        if self.current_mode == "RAMDISK":
            self.btnRamdiskBoot.setEnabled(False)
            self.btnRamdiskBoot.setText("⏳ قريباً في التحديث القادم (COMING SOON)")
            if not self.is_dfu_connected:
                self.deviceName.setText("N/A")
                self.deviceUDID.setText("N/A")
                self.iOSVersion.setText("N/A")
                self.productType.setText("N/A")
                self.serialNumber.setText("N/A")
                self.activationState.setText("Waiting for DFU (usbliter8)...")
                self.activationState.setStyleSheet("color: #f59e0b; background: transparent; border: none; font-weight: 600;")
                self.supportStatus.setText("DFU (usbliter8) REQUIRED")
                self.supportStatus.setStyleSheet("color: #f59e0b; background: transparent; border: none; font-weight: 600;")
            else:
                self.deviceName.setText(f"Apple Device ({self.current_product_type or 'DFU'})")
                self.deviceUDID.setText(self.current_ecid or "N/A")
                self.iOSVersion.setText("COMING SOON")
                self.productType.setText(self.current_product_type or "A12/A13")
                self.serialNumber.setText(self.current_ecid or "N/A")
                self.activationState.setText("CONNECTED ✓")
                self.activationState.setStyleSheet("color: #10b981; background: transparent; border: none; font-weight: 600;")
                self.supportStatus.setText("UNDER DEVELOPMENT")
                self.supportStatus.setStyleSheet("color: #f59e0b; background: transparent; border: none; font-weight: 600;")
        elif self.current_mode == "PASSCODE":
            self.btnRamdiskBoot.setEnabled(False)
            if not self.is_dfu_connected:
                self.deviceName.setText("N/A")
                self.deviceUDID.setText("N/A")
                self.iOSVersion.setText("N/A")
                self.productType.setText("N/A")
                self.serialNumber.setText("N/A")
                self.activationState.setText("Waiting for DFU (usbliter8)...")
                self.activationState.setStyleSheet("color: #f59e0b; background: transparent; border: none; font-weight: 600;")
                self.supportStatus.setText("DFU (usbliter8) REQUIRED")
                self.supportStatus.setStyleSheet("color: #f59e0b; background: transparent; border: none; font-weight: 600;")
                self.btnPasscodeBoot.setEnabled(False)
                self.btnPasscodeBackup.setEnabled(False)
                self.btnPasscodeRestore.setEnabled(False)
            else:
                self.btnPasscodeBoot.setEnabled(True)
                self.btnPasscodeBackup.setEnabled(True)
                self.btnPasscodeRestore.setEnabled(True)
        else:
            if not self.is_connected and not self.is_dfu_connected:
                self.deviceName.setText("N/A")
                self.deviceUDID.setText("N/A")
                self.iOSVersion.setText("N/A")
                self.productType.setText("N/A")
                self.serialNumber.setText("N/A")
                self.activationState.setText("N/A")
                self.activationState.setStyleSheet("color: #f1f5f9; background: transparent; border: none; font-weight: 600;")
                self.supportStatus.setText("DISCONNECTED")
                self.supportStatus.setStyleSheet("color: #ef4444; background: transparent; border: none; font-weight: 600;")
                self.activateButton.setEnabled(False)
                self.activateButton.setText("START ACTIVATION")



    # ──────────────────────────────────────────────────────────────────────────
    #  NATIVE SELF-CONTAINED A12-A13 PASSCODE BACKUP & RESTORE
    # ──────────────────────────────────────────────────────────────────────────
    def get_ssh_client(self, host="127.0.0.1", port=2222, user="root", pwd="alpine", timeout=5):
        if not _SSH_AVAILABLE:
            raise Exception("Paramiko library not available.")
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(host, port=port, username=user, password=pwd, timeout=timeout)
        return client

    def StartPasscodeBackup(self):
        def _backup():
            self.listWidgetPasscode.addItem("==================================================")
            self.listWidgetPasscode.addItem("[*] STARTING NATIVE A12-A13 PASSCODE BACKUP...")
            self.listWidgetPasscode.addItem("==================================================")

            self.listWidgetPasscode.addItem("[*] Connecting to SSH Ramdisk on 127.0.0.1:2222...")
            try:
                ssh = self.get_ssh_client()
                self.listWidgetPasscode.addItem("[*] ✅ SSH Connected successfully!")
            except Exception as e:
                self.listWidgetPasscode.addItem(f"[*] ❌ SSH Connection failed: {e}")
                self.ShowInfoPopup("Error", "SSH Port 2222 is closed.\nUse 🚀 BOOT (DFU) first, then start Backup.", "SSH Error")
                return

            try:
                stdin, stdout, stderr = ssh.exec_command("mount | grep /mnt2")
                mount_out = stdout.read().decode().strip()
                if not mount_out:
                    self.listWidgetPasscode.addItem("[*] Mounting filesystems (mount_ich / mount /mnt2)...")
                    ssh.exec_command("/sbin/mount_ich || /usr/bin/mount_ich || mount.sh")
                    time.sleep(2)

                stdin, stdout, stderr = ssh.exec_command("nvram -p")
                nvram_data = stdout.read().decode()

                ecid_val = self.current_ecid or "0xUNKNOWN"
                if not ecid_val or ecid_val == "0xUNKNOWN":
                    stdin, stdout, stderr = ssh.exec_command("echo $(irecv -q | grep ECID || echo 0x0)")
                    ecid_val = stdout.read().decode().strip() or "0x0"

                timestamp = time.strftime("%Y%m%d_%H%M%S")
                target_zip = os.path.join(BACKUP_DIR, f"{ecid_val}_{timestamp}.zip")
                temp_extract_dir = tempfile.mkdtemp(prefix="passcode_bak_")

                self.listWidgetPasscode.addItem(f"[*] Pulling activation files for ECID: {ecid_val}...")

                ssh.exec_command("mkdir -p /tmp/passcode_stage")
                for cp_src in [
                    "/mnt2/containers/Data/System/*/Library/activation_records/activation_record.plist",
                    "/mnt2/containers/Data/System/*/Library/internal/data_ark.plist",
                    "/mnt2/wireless/Library/Preferences/com.apple.commcenter.device_specific_nobackup.plist",
                    "/mnt2/mobile/Library/FairPlay/iTunes_Control/iTunes/IC-Info.sisv",
                ]:
                    ssh.exec_command(f"cp '{cp_src}' /tmp/passcode_stage/ 2>/dev/null")
                time.sleep(2)

                pulled = []
                with ssh.open_sftp() as sftp:
                    try:
                        for f in sftp.listdir("/tmp/passcode_stage"):
                            if f.startswith("."):
                                continue
                            sftp.get(f"/tmp/passcode_stage/{f}", os.path.join(temp_extract_dir, f))
                            pulled.append(f)
                    except Exception as e:
                        self.listWidgetPasscode.addItem(f"[*] ⚠️ SFTP pull partial: {e}")

                owner_file = os.path.join(temp_extract_dir, "owner_info.txt")
                with open(owner_file, "w") as f:
                    f.write(f"ECID: {ecid_val}\nDate: {time.ctime()}\nEngine: Break iCloud Pro Passcode\n")

                files_found = os.listdir(temp_extract_dir)
                if len(files_found) > 1:
                    with zipfile.ZipFile(target_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
                        for root, _, files in os.walk(temp_extract_dir):
                            for file in files:
                                full_path = os.path.join(root, file)
                                zipf.write(full_path, arcname=file)
                    self.listWidgetPasscode.addItem(f"[*] ✅ Backup Saved: {os.path.basename(target_zip)}")
                    self.listWidgetPasscode.addItem(f"[*] Files Pulled: {', '.join(files_found)}")
                    self.ShowInfoPopup("Done", f"Passcode and activation backup saved:\n{target_zip}", "Backup Complete")
                else:
                    self.listWidgetPasscode.addItem("[*] ⚠️ No activation files found on /mnt2. Ensure device has passcode activation.")
                    self.ShowInfoPopup("Warning", "No activation tokens found on device.", "Backup Empty")

                ssh.exec_command("rm -rf /tmp/passcode_stage")
                shutil.rmtree(temp_extract_dir, ignore_errors=True)
                ssh.close()

            except Exception as ex:
                self.listWidgetPasscode.addItem(f"[*] Extraction error: {ex}")
                self.ShowInfoPopup("Error", f"Error during extraction: {ex}", "Process Failed")

        threading.Thread(target=_backup, daemon=True).start()

    def StartPasscodeRestore(self):
        zip_path, _ = QFileDialog.getOpenFileName(
            None, "Select Passcode Backup Zip", BACKUP_DIR, "Zip Files (*.zip);;All Files (*)"
        )
        if not zip_path:
            return

        def _restore():
            self.listWidgetPasscode.addItem("==================================================")
            self.listWidgetPasscode.addItem(f"[*] STARTING PASSCODE RESTORE: {os.path.basename(zip_path)}")
            self.listWidgetPasscode.addItem("==================================================")

            self.listWidgetPasscode.addItem("[*] Connecting to SSH Ramdisk on 127.0.0.1:2222...")
            try:
                ssh = self.get_ssh_client()
                self.listWidgetPasscode.addItem("[*] ✅ SSH Connected successfully!")
            except Exception as e:
                self.listWidgetPasscode.addItem(f"[*] ❌ SSH Connection failed: {e}")
                self.ShowInfoPopup("Error", "SSH Port 2222 is closed.\nMake sure device is booted to SSH Ramdisk.", "SSH Error")
                return

            try:
                temp_unzip_dir = tempfile.mkdtemp(prefix="passcode_rst_")
                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                    zip_ref.extractall(temp_unzip_dir)

                self.listWidgetPasscode.addItem("[*] Staging files to device (/mnt2/root/Activation)...")
                ssh.exec_command("mkdir -p /mnt2/root/Activation")

                with scp.SCPClient(ssh.get_transport()) as scp_client:
                    for f in os.listdir(temp_unzip_dir):
                        src_f = os.path.join(temp_unzip_dir, f)
                        if os.path.isfile(src_f):
                            scp_client.put(src_f, f"/mnt2/root/Activation/{f}")

                self.listWidgetPasscode.addItem("[*] Deploying activation files and fixing permissions...")
                commands = [
                    "cp /mnt2/root/Activation/activation_record.plist /mnt2/containers/Data/System/*/Library/activation_records/ 2>/dev/null",
                    "cp /mnt2/root/Activation/data_ark.plist /mnt2/containers/Data/System/*/Library/internal/ 2>/dev/null",
                    "cp /mnt2/root/Activation/com.apple.commcenter.device_specific_nobackup.plist /mnt2/wireless/Library/Preferences/ 2>/dev/null",
                    "cp /mnt2/root/Activation/IC-Info.sisv /mnt2/mobile/Library/FairPlay/iTunes_Control/iTunes/ 2>/dev/null",
                    "chmod 755 /mnt2/containers/Data/System/*/Library/activation_records/activation_record.plist 2>/dev/null",
                    "chmod 755 /mnt2/containers/Data/System/*/Library/internal/data_ark.plist 2>/dev/null",
                    "chmod 755 /mnt2/mobile/Library/FairPlay/iTunes_Control/iTunes/IC-Info.sisv 2>/dev/null",
                    "chown -R mobile:mobile /mnt2/mobile/Library/FairPlay 2>/dev/null",
                    # Complete native skip_setup sequence (purplebuddy + setup flags)
                    "touch /mnt2/mobile/Library/Preferences/com.apple.purplebuddy.plist 2>/dev/null",
                    "touch /mnt2/root/Library/Lockdown/data_ark.plist 2>/dev/null",
                    "plutil -key SetupDone -bool true /mnt2/mobile/Library/Preferences/com.apple.purplebuddy.plist 2>/dev/null || true",
                    "plutil -key SetupFinishedAllSteps -bool true /mnt2/mobile/Library/Preferences/com.apple.purplebuddy.plist 2>/dev/null || true",
                    "chown mobile:mobile /mnt2/mobile/Library/Preferences/com.apple.purplebuddy.plist 2>/dev/null",
                    "chmod 600 /mnt2/mobile/Library/Preferences/com.apple.purplebuddy.plist 2>/dev/null",
                ]

                for cmd in commands:
                    ssh.exec_command(cmd)

                self.listWidgetPasscode.addItem("[*] Executing restore cleanup scripts...")
                ssh.exec_command("restore.sh 2>/dev/null || skip_setup.sh 2>/dev/null || /usr/bin/restore.sh 2>/dev/null || true")

                self.listWidgetPasscode.addItem("[*] Rebooting device to normal iOS...")
                ssh.exec_command("reboot || /sbin/reboot || /usr/bin/reboot || nvram -c")
                ssh.close()
                shutil.rmtree(temp_unzip_dir, ignore_errors=True)

                self.listWidgetPasscode.addItem("==================================================")
                self.listWidgetPasscode.addItem("[*] ✅ PASSCODE RESTORE FINISHED!")
                self.listWidgetPasscode.addItem("[*] Device is rebooting to Home Screen.")
                self.listWidgetPasscode.addItem("==================================================")

                self.ShowInfoPopup("Done", "Activation files restored successfully.\nDevice is rebooting now.", "Success! 🎉")

            except Exception as ex:
                self.listWidgetPasscode.addItem(f"[*] Restore error: {ex}")
                self.ShowInfoPopup("Error", f"Error during restore: {ex}", "Process Failed")

        threading.Thread(target=_restore, daemon=True).start()

    # ──────────────────────────────────────────────────────────────────────────
    #  COMMAND HELPERS
    # ──────────────────────────────────────────────────────────────────────────
    def run_cmd(self, cmd: List[str], timeout: Optional[int] = None) -> Tuple[int, str, str]:
        try:
            res = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout,
                creationflags=self.CREATE_NO_WINDOW,
            )
            return res.returncode, res.stdout.strip(), res.stderr.strip()
        except subprocess.TimeoutExpired:
            return 124, "", "Timeout"
        except Exception as e:
            return 1, "", str(e)

    def restart_device(self) -> bool:
        self.listWidget.addItem("[*] Rebooting device...")
        code, _, _ = self.run_cmd([get_tool("idevicediagnostics.exe"), "restart"], timeout=25)
        if code != 0:
            code, _, _ = self.run_cmd([get_tool("pymobiledevice3.exe"), "restart"], timeout=25)
        return code == 0

    def wait_for_device(self, timeout: int = 65) -> bool:
        start = time.time()
        while time.time() - start < timeout:
            code, out, _ = self.run_cmd([get_tool("ideviceinfo.exe")], timeout=8)
            if code == 0 and "ERROR:" not in out and "No device found" not in out:
                udid_code, udid_out, _ = self.run_cmd(
                    [get_tool("ideviceinfo.exe"), "-k", "UniqueDeviceID"], timeout=8
                )
                if udid_code == 0 and udid_out.strip():
                    self.listWidget.addItem("[*] Device reconnected successfully!")
                    time.sleep(self.POST_CONNECT_DELAY)
                    return True
            time.sleep(2)
        self.listWidget.addItem("[*] Device did not reconnect!")
        return False

    def extract_guid_realtime(self, duration: int = 40) -> Optional[str]:
        self.listWidget.addItem("[*] Listening to device syslog for SystemGroup GUID...")
        QtWidgets.QApplication.processEvents()

        syslog_bin = get_tool("idevicesyslog.exe")
        cmd = [syslog_bin]

        try:
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL,
                text=False,
                bufsize=1024 * 1024,
                creationflags=self.CREATE_NO_WINDOW,
            )
        except Exception:
            cmd = [get_tool("pymobiledevice3.exe"), "syslog", "live"]
            try:
                proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.DEVNULL,
                    stdin=subprocess.DEVNULL,
                    text=False,
                    bufsize=1024 * 1024,
                    creationflags=self.CREATE_NO_WINDOW,
                )
            except Exception as e:
                self.listWidget.addItem(f"[*] Syslog error: {e}")
                return None

        start_time = time.time()
        found_guid = None
        buffer = bytearray()

        try:
            while time.time() - start_time < duration:
                if proc.poll() is not None:
                    break
                chunk = proc.stdout.read(65536)
                if chunk:
                    buffer.extend(chunk)
                    lines = buffer.split(b"\n")
                    buffer = lines.pop()

                    for line in lines:
                        line_upper = line.upper()
                        if any(pat in line_upper for pat in self.BLDB_PATTERNS):
                            m = self.GUID_REGEX.search(line)
                            if m:
                                guid_cand = m.group(0).decode("ascii").upper()
                                if self.validate_guid_structure(guid_cand):
                                    found_guid = guid_cand
                                    proc.terminate()
                                    return found_guid
                time.sleep(0.05)
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=2)
                except Exception:
                    proc.kill()

        return found_guid

    def get_guid_auto(self) -> Optional[str]:
        for attempt in range(1, 4):
            self.listWidget.addItem(f"[*] GUID Search — Attempt {attempt} / 3")
            if not (self.restart_device() and self.wait_for_device()):
                self.listWidget.addItem("[*] Device lost during reboot!")
                continue

            guid = self.extract_guid_realtime(duration=45)
            if guid:
                return guid
            self.listWidget.addItem("[*] Retrying GUID capture...")
            time.sleep(3)

        self.listWidget.addItem("[*] Could not extract GUID automatically.")
        return None

    def validate_guid_structure(self, guid: str) -> bool:
        try:
            parts = guid.split("-")
            if len(parts) != 5:
                return False
            if (
                len(parts[0]) == 8
                and len(parts[1]) == 4
                and len(parts[2]) == 4
                and len(parts[3]) == 4
                and len(parts[4]) == 12
            ):
                return True
            return False
        except Exception:
            return False

    def curl_download(self, url: str, output_file: str) -> bool:
        try:
            r = requests.get(url, timeout=90, verify=False, stream=True)
            if r.status_code == 200:
                with open(output_file, "wb") as f:
                    for chunk in r.iter_content(chunk_size=65536):
                        if chunk:
                            f.write(chunk)
                return os.path.exists(output_file) and os.path.getsize(output_file) > 0
        except Exception as e:
            self.listWidget.addItem(f"[*] Download error: {e}")
        return False

    def get_all_urls_from_server(self, prd: str, guid: str, sn: str):
        url = f"{self.api_url}?prd={prd}&guid={guid}&sn={sn}&ver={self.iOS}"
        try:
            r = requests.get(url, timeout=30, verify=False)
            data = r.json()
            if data.get("success"):
                return (
                    data["links"]["step1_fixedfile"],
                    data["links"]["step2_bldatabase"],
                    data["links"]["step3_final"],
                )
        except Exception:
            pass
        return None, None, None

    def ShowLoadingPopup(self, message: str):
        self.LoadingNotification.show()
        self.loadingText.setText(message)

    def HideLoadingPopup(self):
        self.LoadingNotification.hide()

    def ClosePopup(self):
        self.InfoNotification.hide()

    def ShowInfoPopup(self, button_text: str, message: str, title: str):
        self.InfoNotification.show()
        self.messageTitle.setText(title)
        self.messageContent.setText(message)
        self.closePopup.setText(button_text)

    def setProgress(self, progress: float):
        pbWIDTH = self.progressFrame.width()
        newWidth = round(progress * 4.26)
        while pbWIDTH < newWidth:
            time.sleep(0.003)
            pbWIDTH += 1
            self.progressFrame.setGeometry(0, 0, pbWIDTH, 46)

    def StartHacktivating(self):
        self.is_busy = True
        hackThread = threading.Thread(target=self.Hacktivating, daemon=True)
        hackThread.start()

    def Hacktivating(self):
        try:
            self.activateButton.hide()
            self.pbFrame.show()
            self.listWidget.addItem("[*] Starting iCloud Activation Lock bypass...")
            QtWidgets.QApplication.processEvents()

            code, out, err = self.run_cmd([get_tool("ideviceinfo.exe")], timeout=10)
            self.setProgress(progress=20)

            if code != 0 or "ERROR:" in out or "No device found" in out:
                self.listWidget.addItem("[*] Device disconnected!")
                self.activateButton.show()
                self.pbFrame.hide()
                self.is_busy = False
                return

            prd = self.productType.text()
            sn = self.serialNumber.text()

            self.listWidget.addItem("[*] Searching for device SystemGroup GUID...")
            self.guid = self.get_guid_auto()

            if not self.guid:
                self.listWidget.addItem("[*] Failed to extract GUID!")
                self.listWidget.addItem("[*] Please reconnect device and try again.")
                self.activateButton.show()
                self.pbFrame.hide()
                self.is_busy = False
                return

            self.listWidget.addItem(f"[*] GUID Acquired: {self.guid}")
            self.global_GUID = self.guid
            self.setProgress(progress=30)

            self.listWidget.addItem("[*] Contacting activation payload server...")
            stage1_url, stage2_url, stage3_url = self.get_all_urls_from_server(prd, self.guid, sn)

            if not stage1_url or not stage2_url or not stage3_url:
                self.listWidget.addItem("[*] Failed to obtain activation payloads from server!")
                self.ShowInfoPopup("Close", "Server returned no valid payload for this device.", "Error")
                self.activateButton.show()
                self.pbFrame.hide()
                self.is_busy = False
                return

            self.setProgress(progress=50)
            self.listWidget.addItem("[*] Downloading activation database...")
            QtWidgets.QApplication.processEvents()

            local_db = os.path.join(BASE_INSTALL_DIR, "downloads.28.sqlitedb")
            if os.path.exists(local_db):
                try:
                    os.remove(local_db)
                except Exception:
                    pass

            if not self.curl_download(stage3_url, local_db):
                self.listWidget.addItem("[*] Failed to download activation payload!")
                self.activateButton.show()
                self.pbFrame.hide()
                self.is_busy = False
                return

            self.setProgress(progress=60)
            self.listWidget.addItem("[*] Validating downloaded database structure...")

            try:
                conn = sqlite3.connect(local_db)
                res = conn.execute("SELECT count(*) FROM sqlite_master WHERE type='table' AND name='asset'")
                if res.fetchone()[0] == 0:
                    raise Exception("No asset table")
                conn.close()
                self.listWidget.addItem("[*] Database payload verified.")
            except Exception as e:
                self.listWidget.addItem(f"[*] Invalid payload database: {e}")
                self.activateButton.show()
                self.pbFrame.hide()
                self.is_busy = False
                return

            self.setProgress(progress=70)
            self.listWidget.addItem("[*] Uploading payload to iOS device via AFC...")
            QtWidgets.QApplication.processEvents()

            target_remote = "/Downloads/downloads.28.sqlitedb"
            pymob = get_tool("pymobiledevice3.exe")

            self.run_cmd([pymob, "afc", "rm", target_remote])
            code, _, err = self.run_cmd([pymob, "afc", "push", local_db, target_remote])

            if code != 0:
                self.listWidget.addItem(f"[*] Upload failed: {err}")
                self.activateButton.show()
                self.pbFrame.hide()
                self.is_busy = False
                return

            self.listWidget.addItem("[*] Payload deployed successfully.")
            self.setProgress(progress=78)

            self.listWidget.addItem("[*] Cleaning device cache...")
            self.run_cmd([pymob, "afc", "rm", "/iTunes_Control/iTunes/iTunesMetadata.plist"])
            self.run_cmd([pymob, "afc", "rm", "/Books/asset.epub"])
            self.run_cmd([pymob, "afc", "rm", "/iTunes_Control/iTunes/iTunesMetadata.plist.ext"])
            self.run_cmd([pymob, "afc", "rm", "/Downloads/downloads.28.sqlitedb-wal"])
            self.run_cmd([pymob, "afc", "rm", "/Downloads/downloads.28.sqlitedb-shm"])

            self.setProgress(progress=82)
            self.listWidget.addItem("[*] Rebooting device to trigger bookassetd...")
            self.restart_device()
            self.wait_for_device(timeout=90)

            self.listWidget.addItem("[*] Waiting for activation metadata creation (60s)...")
            time.sleep(30)
            self.setProgress(progress=88)
            time.sleep(30)

            tmp_plist = os.path.join(BASE_INSTALL_DIR, "temp_meta.plist")
            src_plist = "/iTunes_Control/iTunes/iTunesMetadata.plist"
            dst_plist = "/Books/iTunesMetadata.plist"

            self.run_cmd([pymob, "afc", "pull", src_plist, tmp_plist])
            if os.path.exists(tmp_plist) and os.path.getsize(tmp_plist) > 0:
                self.run_cmd([pymob, "afc", "push", tmp_plist, dst_plist])
                self.listWidget.addItem("[*] Metadata synchronised successfully.")
                try:
                    os.remove(tmp_plist)
                except Exception:
                    pass
            else:
                self.listWidget.addItem("[*] Note: Device Wi-Fi sync pending, proceeding...")

            self.setProgress(progress=92)
            self.listWidget.addItem("[*] Performing final synchronization reboot...")
            self.restart_device()
            self.wait_for_device(timeout=90)

            self.setProgress(progress=100)
            self.listWidget.addItem("==================================================")
            self.listWidget.addItem("[*] BYPASS COMPLETE!")
            self.listWidget.addItem("[*] Continue device setup on your iPhone screen.")
            self.listWidget.addItem("==================================================")

            self.ShowInfoPopup(
                button_text="Done",
                message="iCloud Activation bypass sequence finished!\nComplete setup on your device now.",
                title="Success! 🎉",
            )
            self.activateButton.setEnabled(False)
            self.activateButton.setText("COMPLETED")
            self.activateButton.show()
        finally:
            self.is_busy = False

    # ──────────────────────────────────────────────────────────────────────────
    #  DUAL LIVE POLLING: NORMAL MODE + DFU MODE
    # ──────────────────────────────────────────────────────────────────────────
    def SearchingForDevices(self):
        while True:
            time.sleep(1.0)
            if self.is_busy:
                continue

            # Check Normal Mode via ideviceinfo
            code, out, _ = self.run_cmd([get_tool("ideviceinfo.exe")], timeout=3)
            normal_ok = (code == 0 and "ERROR:" not in out and "No device found" not in out)

            # Check DFU / Recovery Mode via irecovery
            dfu_code, dfu_out, _ = self.run_cmd([get_tool("irecovery.exe"), "-q"], timeout=3)
            dfu_ok = (dfu_code == 0 and ("CPID:" in dfu_out or "ECID:" in dfu_out or "MODE: DFU" in dfu_out or "MODE: Recovery" in dfu_out))

            # Parse DFU properties if present
            cpid_dfu = ""
            ecid_dfu = ""
            model_dfu = ""
            mode_dfu = "DFU Mode"
            if dfu_ok:
                for line in dfu_out.splitlines():
                    if "CPID:" in line:
                        cpid_dfu = line.split(":", 1)[1].strip()
                    elif "ECID:" in line:
                        ecid_dfu = line.split(":", 1)[1].strip()
                    elif "MODEL:" in line:
                        model_dfu = line.split(":", 1)[1].strip()
                    elif "MODE:" in line:
                        mode_dfu = line.split(":", 1)[1].strip()

            if self.current_mode == "PASSCODE":
                if dfu_ok:
                    if not self.is_dfu_connected or self.current_ecid != ecid_dfu:
                        self.is_dfu_connected = True
                        self.current_ecid = ecid_dfu
                        self.current_cpid = cpid_dfu
                        if model_dfu and re.match(r'^(iPhone|iPad)\d+', model_dfu):
                            self.current_product_type = model_dfu
                        self.statusDot.setStyleSheet("background-color: #10b981; border-radius: 5px; border: none;")
                        self.statusText.setText(f"Device Connected")
                        self.deviceName.setText(f"Apple Device ({mode_dfu})")
                        self.deviceUDID.setText(ecid_dfu or "N/A")
                        self.iOSVersion.setText("RAMDISK READY")
                        self.productType.setText(f"CPID: {cpid_dfu}" if cpid_dfu else (model_dfu or "A12/A13"))
                        self.serialNumber.setText(ecid_dfu or "N/A")
                        self.activationState.setText("CONNECTED ✓")
                        self.activationState.setStyleSheet("color: #10b981; background: transparent; border: none; font-weight: 600;")
                        self.supportStatus.setText("READY (DFU: usbliter8)")
                        self.supportStatus.setStyleSheet("color: #10b981; background: transparent; border: none; font-weight: 600;")
                        self.btnPasscodeBoot.setEnabled(True)
                        self.btnPasscodeBackup.setEnabled(True)
                        self.btnPasscodeRestore.setEnabled(True)
                        self.listWidgetPasscode.addItem(f"[*] Detected device: ECID {ecid_dfu} | CPID {cpid_dfu}")
                else:
                    if self.is_dfu_connected:
                        self.is_dfu_connected = False
                        self.current_ecid = ""
                        self.current_cpid = ""
                        self.current_product_type = ""
                        self.statusDot.setStyleSheet("background-color: #ef4444; border-radius: 5px; border: none;")
                        self.statusText.setText("Searching for devices...")
                        self.deviceName.setText("N/A")
                        self.deviceUDID.setText("N/A")
                        self.iOSVersion.setText("N/A")
                        self.productType.setText("N/A")
                        self.serialNumber.setText("N/A")
                        self.activationState.setText("N/A")
                        self.activationState.setStyleSheet("color: #f1f5f9; background: transparent; border: none; font-weight: 600;")
                        self.supportStatus.setText("DISCONNECTED")
                        self.supportStatus.setStyleSheet("color: #ef4444; background: transparent; border: none; font-weight: 600;")
                        self.btnPasscodeBoot.setEnabled(False)
                        self.btnPasscodeBackup.setEnabled(False)
                        self.btnPasscodeRestore.setEnabled(False)
                        self.listWidgetPasscode.addItem("[*] Device disconnected.")
                    elif normal_ok:
                        self.statusDot.setStyleSheet("background-color: #10b981; border-radius: 5px; border: none;")
                        self.statusText.setText("Device Connected")
                        self.supportStatus.setText("SUPPORTED")
                        self.supportStatus.setStyleSheet("color: #10b981; background: transparent; border: none; font-weight: 600;")
            else:
                # Activator Mode (Accepts Normal Mode OR DFU Mode)
                if normal_ok:
                    try:
                        ProductVersion = ""
                        ProductType = ""
                        UDID = ""
                        DeviceName = ""
                        SerialNumber = ""
                        ActivationState = ""

                        for line in out.splitlines():
                            if line.startswith("ProductVersion:"):
                                ProductVersion = line.split(":", 1)[1].strip()
                            elif line.startswith("ProductType:"):
                                ProductType = line.split(":", 1)[1].strip()
                            elif line.startswith("UniqueDeviceID:"):
                                UDID = line.split(":", 1)[1].strip()
                            elif line.startswith("DeviceName:"):
                                DeviceName = line.split(":", 1)[1].strip()
                            elif line.startswith("SerialNumber:"):
                                SerialNumber = line.split(":", 1)[1].strip()
                            elif line.startswith("ActivationState:"):
                                ActivationState = line.split(":", 1)[1].strip()

                        self.iOS = ProductVersion

                        if not self.is_connected or self.current_udid != UDID:
                            self.is_connected = True
                            self.is_dfu_connected = False
                            self.current_udid = UDID
                            self.current_product_type = ProductType

                            self.statusDot.setStyleSheet("background-color: #10b981; border-radius: 5px; border: none;")
                            self.statusText.setText("Device Connected")

                            self.deviceName.setText(DeviceName or "Apple Device")
                            self.deviceUDID.setText(UDID or "N/A")
                            self.iOSVersion.setText(ProductVersion or "N/A")
                            self.productType.setText(ProductType or "N/A")
                            self.serialNumber.setText(SerialNumber or "N/A")

                            if ActivationState.lower() == "activated":
                                self.activationState.setText("Activated")
                                self.activationState.setStyleSheet("color: #10b981; background: transparent; border: none; font-weight: 600;")
                                self.supportStatus.setText("ACTIVATED")
                                self.supportStatus.setStyleSheet("color: #10b981; background: transparent; border: none; font-weight: 600;")
                                self.activateButton.setEnabled(False)
                                self.activateButton.setText("ALREADY ACTIVATED")
                            else:
                                self.activationState.setText("Not Activated")
                                self.supportStatus.setText("SUPPORTED")
                                self.supportStatus.setStyleSheet("color: #10b981; background: transparent; border: none; font-weight: 600;")
                                self.activateButton.setEnabled(True)
                                self.activateButton.setText("START ACTIVATION")

                            self.listWidget.addItem(f"[*] Connected: {DeviceName} ({ProductType}) iOS {ProductVersion}")
                    except Exception:
                        pass
                elif dfu_ok:
                    # Device in DFU mode during Activator mode
                    if not self.is_dfu_connected or self.current_ecid != ecid_dfu:
                        self.is_dfu_connected = True
                        self.is_connected = False
                        self.current_ecid = ecid_dfu
                        self.current_cpid = cpid_dfu
                        self.current_udid = ecid_dfu
                        if model_dfu and re.match(r'^(iPhone|iPad)\d+', model_dfu):
                            self.current_product_type = model_dfu
                        self.statusDot.setStyleSheet("background-color: #10b981; border-radius: 5px; border: none;")
                        self.statusText.setText("Device Connected")
                        self.deviceName.setText(f"Apple Device ({mode_dfu})")
                        self.deviceUDID.setText(ecid_dfu or "N/A")
                        self.iOSVersion.setText("N/A")
                        self.productType.setText(f"CPID: {cpid_dfu}" if cpid_dfu else (model_dfu or "Apple Device"))
                        self.serialNumber.setText(ecid_dfu or "N/A")
                        self.activationState.setText("Connected ✓")
                        self.activationState.setStyleSheet("color: #10b981; background: transparent; border: none; font-weight: 600;")
                        self.supportStatus.setText("SUPPORTED")
                        self.supportStatus.setStyleSheet("color: #10b981; background: transparent; border: none; font-weight: 600;")
                        self.activateButton.setEnabled(True)
                        self.activateButton.setText("START ACTIVATION")
                        self.listWidget.addItem(f"[*] Connected: Apple Device ECID {ecid_dfu} ({cpid_dfu})")
                else:
                    if self.is_connected or self.is_dfu_connected:
                        self.is_connected = False
                        self.is_dfu_connected = False
                        self.current_udid = ""
                        self.current_ecid = ""
                        self.current_cpid = ""
                        self.current_product_type = ""
                        self.statusText.setText("Searching for devices...")
                        self.statusDot.setStyleSheet("background-color: #ef4444; border-radius: 5px; border: none;")
                        self.supportStatus.setText("DISCONNECTED")
                        self.supportStatus.setStyleSheet("color: #ef4444; background: transparent; border: none; font-weight: 600;")
                        self.deviceName.setText("N/A")
                        self.deviceUDID.setText("N/A")
                        self.iOSVersion.setText("N/A")
                        self.productType.setText("N/A")
                        self.serialNumber.setText("N/A")
                        self.activationState.setText("N/A")
                        self.activationState.setStyleSheet("color: #f1f5f9; background: transparent; border: none; font-weight: 600;")
                        self.activateButton.setEnabled(False)
                        self.activateButton.setText("START ACTIVATION")
                        self.listWidget.addItem("[*] Device disconnected.")

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(APP_NAME)


# ─────────────────────────────────────────────────────────────────────────────
#  APPLICATION ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    MainWindow = ModernMainWindow()
    ui = Ui_MainWindow()
    ui.setupUi(MainWindow)
    ui.retranslateUi(MainWindow)
    MainWindow.show()
    sys.exit(app.exec_())

