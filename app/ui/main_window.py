"""Main Aurora Glass application window."""

from PySide6.QtCore import (
    Qt,
    QPropertyAnimation,
    QEasingCurve,
)
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QFrame,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QStackedWidget,
    QApplication,
    QSizeGrip,
    QButtonGroup,
)

from app.config import resource_path
from app.ui.theme import stylesheet
from app.ui.widgets import button, TitleBar, show_error
from app.ui.pages.workspace import WorkspacePage
from app.ui.pages.batch import BatchPage
from app.ui.pages.history import HistoryPage
from app.ui.pages.settings import SettingsPage
from app.ui.pages.information import InformationPage


class MainWindow(QMainWindow):

    def __init__(self, controller):
        super().__init__()

        self.controller = controller

        self.setWindowTitle("BG Studio AI")

        self.setWindowIcon(
            QIcon(str(resource_path("assets/logo.svg")))
        )

        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.FramelessWindowHint
        )

        self.resize(1200, 760)
        self.setMinimumSize(960, 640)

        self.collapsed = controller.settings.get(
            "sidebar_collapsed", False
        )

        root = QWidget()
        root.setObjectName("root")

        self.setCentralWidget(root)

        layout = QVBoxLayout(root)

        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        layout.addWidget(TitleBar(self))

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)

        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")

        self.sidebar.setFixedWidth(
            64 if self.collapsed else 220
        )

        sidebar_layout = QVBoxLayout(self.sidebar)

        sidebar_layout.setContentsMargins(
            8, 12, 8, 12
        )

        self.toggle = button(
            "☰", self.toggle_sidebar
        )

        sidebar_layout.addWidget(self.toggle)

        self.stack = QStackedWidget()

        self.pages = [
            WorkspacePage(controller),
            BatchPage(controller),
            HistoryPage(controller),
            SettingsPage(controller),
            InformationPage(controller, "help"),
            InformationPage(controller, "about"),
        ]

        self.navigation = [
            ("workspace", "▣"),
            ("batch", "▤"),
            ("history", "◷"),
            ("settings", "⚙"),
            ("help", "?"),
            ("about", "ⓘ"),
        ]

        self.nav_buttons = []

        self.group = QButtonGroup(self)
        self.group.setExclusive(True)

        for index, page in enumerate(self.pages):

            self.stack.addWidget(page)

            nav = button("")

            nav.setObjectName("navigation")
            nav.setCheckable(True)

            nav.clicked.connect(
                lambda checked=False, i=index:
                self.stack.setCurrentIndex(i)
            )

            self.group.addButton(nav, index)

            sidebar_layout.addWidget(nav)

            self.nav_buttons.append(nav)

        sidebar_layout.addStretch()

        self.provider_label = QLabel("Cutout Labs")
        sidebar_layout.addWidget(self.provider_label)

        self.version = QLabel("v1.0.0")
        sidebar_layout.addWidget(self.version)

        body.addWidget(self.sidebar)
        body.addWidget(self.stack, 1)

        layout.addLayout(body, 1)

        footer = QHBoxLayout()
        footer.setContentsMargins(12, 4, 4, 4)

        self.status = QLabel()

        footer.addWidget(self.status)
        footer.addStretch()

        footer.addWidget(QLabel("Skill to Startup"))
        footer.addWidget(QSizeGrip(self))

        layout.addLayout(footer)

        self.nav_buttons[0].setChecked(True)

        controller.translator.changed.connect(
            self.retranslate
        )

        controller.theme_changed.connect(
            self.apply_theme
        )

        controller.busy_changed.connect(
            self.update_status
        )

        self.apply_theme(
            controller.settings.get("theme")
        )

        self.retranslate()

    def apply_theme(self, theme):

        QApplication.instance().setStyleSheet(
            stylesheet(theme)
        )

    def retranslate(self):

        for nav, (key, icon) in zip(
            self.nav_buttons,
            self.navigation,
        ):

            text = self.controller.tr(key)

            nav.setText(
                icon if self.collapsed
                else f"{icon}   {text}"
            )

            nav.setToolTip(text)

        self.provider_label.setVisible(
            not self.collapsed
        )

        self.version.setVisible(
            not self.collapsed
        )

        self.update_status(
            self.controller.is_busy()
        )

    def update_status(self, busy):

        self.status.setText(
            self.controller.tr(
                "processing" if busy else "ready"
            )
        )

    def toggle_sidebar(self):

        self.collapsed = not self.collapsed

        target = 64 if self.collapsed else 220

        self.controller.settings.set(
            "sidebar_collapsed",
            self.collapsed,
        )

        self.sidebar.setMinimumWidth(64)

        self.animation = QPropertyAnimation(
            self.sidebar,
            b"maximumWidth",
            self,
        )

        self.animation.setDuration(180)

        self.animation.setStartValue(
            self.sidebar.width()
        )

        self.animation.setEndValue(target)

        self.animation.setEasingCurve(
            QEasingCurve.Type.InOutCubic
        )

        self.animation.finished.connect(
            lambda: self.sidebar.setFixedWidth(target)
        )

        self.animation.start()
        self.retranslate()

    def closeEvent(self, event):

        if self.controller.is_busy():

            self.controller.cancel()

            show_error(
                self,
                self.controller,
                "exit_busy",
            )

            event.ignore()

        else:
            event.accept()