#!/usr/bin/env python3
"""
Calculadora KDE — Secure Calculator for KDE Neon
Author: engsoft7
License: MIT
"""

import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QGridLayout, QVBoxLayout, QLineEdit, QLabel, QPushButton
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QKeySequence

from motor import Entrada

# ─────────────────────────────────────────────────────────────
#  Stylesheet  (Catppuccin Mocha palette)
# ─────────────────────────────────────────────────────────────
STYLE = """
QMainWindow, QWidget { background-color: #1e1e2e; }

QLineEdit#display {
    background: #11111b;
    color: #cdd6f4;
    border: none;
    border-radius: 8px;
    padding: 12px 16px;
    font-size: 28px;
    font-family: "Noto Mono", monospace;
}

QLabel#history {
    color: #6c7086;
    background: transparent;
    font-size: 13px;
    padding: 0 4px;
}

QPushButton {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 8px;
    font-size: 18px;
    font-family: "Noto Sans";
}
QPushButton:hover   { background-color: #45475a; }
QPushButton:pressed { background-color: #585b70; }

QPushButton[btntype="op"] {
    background-color: #1e1e2e;
    color: #89b4fa;
    border: 1px solid #313244;
}

QPushButton[btntype="equal"] {
    background-color: #89b4fa;
    color: #1e1e2e;
    font-weight: bold;
    border: none;
}
QPushButton[btntype="equal"]:hover { background-color: #74c7ec; }

QPushButton[btntype="clear"] {
    background-color: #1e1e2e;
    color: #f38ba8;
    border: 1px solid #313244;
}
"""

# ─────────────────────────────────────────────────────────────
#  Button grid definition
# ─────────────────────────────────────────────────────────────
BUTTON_LAYOUT = [
    [("C", "clear"), ("⌫", "op"),  ("%", "op"),  ("÷", "op")],
    [("7", "num"),   ("8", "num"), ("9", "num"),  ("×", "op")],
    [("4", "num"),   ("5", "num"), ("6", "num"),  ("−", "op")],
    [("1", "num"),   ("2", "num"), ("3", "num"),  ("+", "op")],
    [("±", "op"),    ("0", "num"), (".", "num"),  ("=", "equal")],
]

SYMBOL_MAP = {"÷": "/", "×": "*", "−": "-"}

# Teclas do teclado que valem por um botão
KEY_MAP = {
    Qt.Key_Return: "=", Qt.Key_Enter: "=",
    Qt.Key_Escape: "C", Qt.Key_Delete: "C",
    Qt.Key_Backspace: "⌫", Qt.Key_F9: "±",
}
CHAR_MAP = {",": ".", "=": "=", "x": "*", "X": "*"}


# ─────────────────────────────────────────────────────────────
#  Main Window
# ─────────────────────────────────────────────────────────────
class CalculatorWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Calculadora")
        self.setFixedSize(340, 500)
        self.setStyleSheet(STYLE)

        self._entrada = Entrada()

        self._build_ui()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        root = QVBoxLayout()
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(8)
        central.setLayout(root)

        self.history_lbl = QLabel("")
        self.history_lbl.setObjectName("history")
        self.history_lbl.setAlignment(Qt.AlignRight)

        self.display = QLineEdit("0")
        self.display.setObjectName("display")
        self.display.setReadOnly(True)
        self.display.setAlignment(Qt.AlignRight)
        # O foco fica na janela, que recebe o teclado
        self.display.setFocusPolicy(Qt.NoFocus)

        root.addWidget(self.history_lbl)
        root.addWidget(self.display)

        grid = QGridLayout()
        grid.setSpacing(8)

        for row, row_data in enumerate(BUTTON_LAYOUT):
            for col, (label, btntype) in enumerate(row_data):
                btn = QPushButton(label)
                btn.setProperty("btntype", btntype)
                btn.setMinimumHeight(58)
                btn.setFocusPolicy(Qt.NoFocus)
                btn.style().unpolish(btn)
                btn.style().polish(btn)
                btn.clicked.connect(lambda _, lbl=label: self._on_press(lbl))
                grid.addWidget(btn, row, col)

        root.addLayout(grid)

    def _on_press(self, key: str):
        self._entrada.tecla(SYMBOL_MAP.get(key, key))
        self.display.setText(self._entrada.visor)
        self.history_lbl.setText(self._entrada.historico)

    def keyPressEvent(self, event):
        if event.matches(QKeySequence.Copy):
            QApplication.clipboard().setText(self.display.text())
            return
        text = event.text()
        key = KEY_MAP.get(event.key()) or CHAR_MAP.get(text, text)
        if len(key) == 1 and key in "0123456789.+-*/^%()=C⌫±" and text != "C":
            self._on_press(key)
        else:
            super().keyPressEvent(event)


# ─────────────────────────────────────────────────────────────
#  Entry point
# ─────────────────────────────────────────────────────────────
def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Calculadora KDE")

    window = CalculatorWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
