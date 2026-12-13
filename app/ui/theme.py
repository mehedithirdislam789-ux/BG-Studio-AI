"""Aurora Glass application styling."""


PALETTES = {
    "dark": {
        "base": "#0B0E17",
        "sidebar": "#141827",
        "panel": "#1C2235",
        "accent": "#A78BFA",
        "blue": "#7DD3FC",
        "hover": "#C4B5FD",
        "text": "#F1F5F9",
        "muted": "#94A3B8",
        "border": "#30384D",
        "button_text": "#0B0E17",
    },
    "light": {
        "base": "#F3F5FC",
        "sidebar": "#E8ECF8",
        "panel": "#FFFFFF",
        "accent": "#7C3AED",
        "blue": "#0284C7",
        "hover": "#8B5CF6",
        "text": "#172033",
        "muted": "#64748B",
        "border": "#D5DBEA",
        "button_text": "#FFFFFF",
    },
}


def stylesheet(theme):

    p = PALETTES.get(theme, PALETTES["dark"])

    return f"""
    QWidget {{
        color: {p["text"]};
        font-family: "Segoe UI";
        font-size: 13px;
    }}

    QMainWindow, QDialog, QMessageBox {{
        background: {p["base"]};
    }}

    QWidget#root {{
        background: {p["base"]};
    }}

    QFrame#sidebar, QFrame#titlebar {{
        background: {p["sidebar"]};
    }}

    QFrame#card {{
        background: {p["panel"]};
        border: 1px solid {p["border"]};
        border-radius: 14px;
    }}

    QLabel#heading {{
        font-size: 25px;
        font-weight: 600;
    }}

    QLabel#muted {{
        color: {p["muted"]};
    }}

    QPushButton {{
        background: {p["panel"]};
        border: 1px solid {p["border"]};
        border-radius: 8px;
        padding: 9px 14px;
        min-height: 18px;
    }}

    QPushButton:hover {{
        border-color: {p["accent"]};
    }}

    QPushButton:pressed {{
        background: {p["sidebar"]};
    }}

    QPushButton:disabled {{
        color: {p["muted"]};
        background: {p["sidebar"]};
    }}

    QPushButton#primary {{
        background: {p["accent"]};
        color: {p["button_text"]};
        border: none;
        font-weight: 600;
    }}

    QPushButton#primary:hover {{
        background: {p["hover"]};
    }}

    QPushButton#navigation {{
        text-align: left;
        border: none;
        background: transparent;
        padding: 12px;
    }}

    QPushButton#navigation:checked {{
        background: {p["panel"]};
        color: {p["accent"]};
        border-left: 3px solid {p["accent"]};
    }}

    QLineEdit, QComboBox, QSpinBox {{
        background: {p["panel"]};
        border: 1px solid {p["border"]};
        border-radius: 8px;
        padding: 8px;
        min-height: 20px;
        selection-background-color: {p["accent"]};
    }}

    QComboBox QAbstractItemView {{
        background: {p["panel"]};
        selection-background-color: {p["accent"]};
        selection-color: {p["button_text"]};
    }}

    QTableWidget {{
        background: {p["panel"]};
        alternate-background-color: {p["sidebar"]};
        border: 1px solid {p["border"]};
        border-radius: 10px;
        gridline-color: {p["border"]};
        selection-background-color: {p["accent"]};
        selection-color: {p["button_text"]};
    }}

    QHeaderView::section {{
        background: {p["sidebar"]};
        border: none;
        padding: 10px;
        font-weight: 600;
    }}

    QProgressBar {{
        background: {p["sidebar"]};
        border: 1px solid {p["border"]};
        border-radius: 5px;
        text-align: center;
        min-height: 12px;
    }}

    QProgressBar::chunk {{
        background: {p["accent"]};
        border-radius: 4px;
    }}

    QSlider::groove:horizontal {{
        background: {p["border"]};
        height: 5px;
        border-radius: 2px;
    }}

    QSlider::handle:horizontal {{
        background: {p["accent"]};
        width: 16px;
        margin: -6px 0;
        border-radius: 8px;
    }}

    QScrollArea {{
        border: none;
        background: transparent;
    }}

    QScrollBar:vertical {{
        background: {p["base"]};
        width: 9px;
    }}

    QScrollBar::handle:vertical {{
        background: {p["border"]};
        border-radius: 4px;
        min-height: 25px;
    }}

    QToolTip {{
        background: {p["panel"]};
        color: {p["text"]};
        border: 1px solid {p["border"]};
        padding: 5px;
    }}
    """