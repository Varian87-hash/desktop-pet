import sys
import os
from PyQt6.QtCore import Qt, QPoint, QTimer
from PyQt6.QtGui import QPixmap, QIcon, QAction
from PyQt6.QtWidgets import (
    QApplication, QLabel, QMenu, QSystemTrayIcon, QMessageBox
)

from cleaner import run_cleanup


ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")
FOX_IMAGE = os.path.join(ASSETS_DIR, "fox_idle.png")
APP_ICON = os.path.join(ASSETS_DIR, "fox.ico")


class PetWindow(QLabel):
    def __init__(self):
        super().__init__()
        self._drag_pos = QPoint()
        self._cleaning = False

        self._setup_window()
        self._setup_tray()
        self._position_bottom_right()

    def _setup_window(self):
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)

        if os.path.exists(FOX_IMAGE):
            pixmap = QPixmap(FOX_IMAGE)
        else:
            # Fallback: simple colored placeholder
            pixmap = QPixmap(120, 160)
            pixmap.fill(Qt.GlobalColor.transparent)

        self.setPixmap(pixmap.scaled(
            120, 160,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        ))
        self.resize(self.pixmap().size())
        self.setToolTip("双击清理系统 / Double-click to clean")

    def _setup_tray(self):
        icon = QIcon(APP_ICON) if os.path.exists(APP_ICON) else self.style().standardIcon(
            self.style().StandardPixmap.SP_ComputerIcon
        )
        self._tray = QSystemTrayIcon(icon, self)
        self._tray.setToolTip("九尾狐桌宠")

        tray_menu = QMenu()
        show_action = QAction("显示 / Show", self)
        quit_action = QAction("退出 / Quit", self)
        show_action.triggered.connect(self.show)
        quit_action.triggered.connect(QApplication.instance().quit)
        tray_menu.addAction(show_action)
        tray_menu.addSeparator()
        tray_menu.addAction(quit_action)

        self._tray.setContextMenu(tray_menu)
        self._tray.activated.connect(self._on_tray_activated)
        self._tray.show()

    def _on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show()
            self.raise_()

    def _position_bottom_right(self):
        screen = QApplication.primaryScreen().availableGeometry()
        margin = 20
        x = screen.right() - self.width() - margin
        y = screen.bottom() - self.height() - margin
        self.move(x, y)

    # --- Mouse events ---

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and not self._drag_pos.isNull():
            self.move(event.globalPosition().toPoint() - self._drag_pos)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and not self._cleaning:
            self._start_cleaning()

    def _show_context_menu(self, pos):
        menu = QMenu(self)
        about_action = menu.addAction("关于 / About")
        menu.addSeparator()
        hide_action = menu.addAction("最小化到托盘 / Minimize")
        quit_action = menu.addAction("退出 / Quit")

        action = menu.exec(self.mapToGlobal(pos))
        if action == about_action:
            QMessageBox.information(
                self,
                "关于九尾狐桌宠",
                "九尾狐桌宠清理工具 v1.0\n\n"
                "双击角色释放内存并清理临时文件。\n"
                "Double-click to clean memory & temp files.\n\n"
                "© 2026",
            )
        elif action == hide_action:
            self.hide()
        elif action == quit_action:
            QApplication.instance().quit()

    # --- Cleaning ---

    def _start_cleaning(self):
        self._cleaning = True
        self.setToolTip("清理中… / Cleaning…")
        # Run on next event loop tick so UI can update
        QTimer.singleShot(50, self._do_clean)

    def _do_clean(self):
        msg = ""
        try:
            result = run_cleanup()
            msg = (
                f"清理完成！\n"
                f"释放磁盘：{result['freed_disk_mb']} MB\n\n"
                f"缓存（清理前）：{result['standby_before_mb']} MB\n"
                f"缓存（清理后）：{result['standby_after_mb']} MB\n"
                f"释放内存：{result['freed_mem_mb']} MB"
            )
        except Exception as e:
            msg = f"清理时出错：{e}"
        finally:
            self._cleaning = False
            self.setToolTip("双击清理系统 / Double-click to clean")

        QMessageBox.information(self, "九尾狐桌宠", msg)
