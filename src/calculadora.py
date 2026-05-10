#!/usr/bin/env python3
"""
Calculadora KDE — Secure Calculator for KDE Neon
Author: seu-usuario
License: MIT
"""

import ast
import operator
import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QGridLayout, QVBoxLayout, QLineEdit, QLabel, QPushButton
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

# ─────────────────────────────────────────────────────────────
#  Secure Math Engine — NO eval(), AST-only
# ─────────────────────────────────────────────────────────────
_SAFE_OPS = {
    ast.Add:  operator.add,
    ast.Sub:  operator.sub,
    ast.Mult: operator.mul,
    ast.Div:  operator.truediv,
    ast.Pow:  operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
    ast.Mod:  operator.mod,
}

_SAFE_NODES = (
    ast.Expression, ast.BinOp, ast.UnaryOp,
    ast.Constant, ast.Add, ast.Sub, ast.Mult,
    ast.Div, ast.Pow, ast.USub, ast.UAdd, ast.Mod,
    ast.Load,
)

MAX_EXPR_LEN  = 200
ALLOWED_CHARS = set("0123456789+-*/().% \t")


def _eval_node(node):
    """Recursively evaluate a safe AST node."""
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError("Unsupported constant type")

    if isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type not in _SAFE_OPS:
            raise ValueError(f"Operator not allowed: {op_type}")
        left  = _eval_node(node.left)
        right = _eval_node(node.right)
        if op_type is ast.Div and right == 0:
            raise ZeroDivisionError
        return _SAFE_OPS[op_type](left, right)

    if isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in _SAFE_OPS:
            raise ValueError(f"Operator not allowed: {op_type}")
        return _SAFE_OPS[op_type](_eval_node(node.operand))

    raise ValueError(f"Node type not allowed: {type(node)}")


def safe_calculate(expr: str) -> str:
    """
    Evaluate a math expression safely without eval().

    Returns the result as a string, or a localised error message.
    """
    expr = expr.strip().replace(",", ".")

    if len(expr) > MAX_EXPR_LEN:
        return "Expressão muito longa"

    if not all(c in ALLOWED_CHARS for c in expr):
        return "Caractere inválido"

    try:
        tree = ast.parse(expr, mode="eval")

        # Whitelist every node in the tree
        for node in ast.walk(tree):
            if not isinstance(node, _SAFE_NODES):
                return "Expressão não permitida"

        result = _eval_node(tree.body)

        if isinstance(result, float):
            if result != result:               # NaN
                return "Indefinido"
            if abs(result) == float("inf"):
                return "Infinito"
            return f"{result:.10g}"

        return str(result)

    except ZeroDivisionError:
        return "Divisão por zero"
    except Exception:
        return "Erro"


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


# ─────────────────────────────────────────────────────────────
#  Main Window
# ─────────────────────────────────────────────────────────────
class CalculatorWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Calculadora")
        self.setFixedSize(340, 500)
        self.setStyleSheet(STYLE)

        self._expr    = ""
        self._new_num = False   # True after '=' — next digit starts fresh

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

        root.addWidget(self.history_lbl)
        root.addWidget(self.display)

        grid = QGridLayout()
        grid.setSpacing(8)

        for row, row_data in enumerate(BUTTON_LAYOUT):
            for col, (label, btntype) in enumerate(row_data):
                btn = QPushButton(label)
                btn.setProperty("btntype", btntype)
                btn.setMinimumHeight(58)
                btn.style().unpolish(btn)
                btn.style().polish(btn)
                btn.clicked.connect(lambda _, lbl=label: self._on_press(lbl))
                grid.addWidget(btn, row, col)

        root.addLayout(grid)

    def _on_press(self, key: str):
        if key == "C":
            self._expr    = ""
            self._new_num = False
            self.display.setText("0")
            self.history_lbl.setText("")

        elif key == "⌫":
            if self._new_num:
                self._expr    = ""
                self._new_num = False
                self.display.setText("0")
            else:
                self._expr = self._expr[:-1]
                self.display.setText(self._expr or "0")

        elif key == "=":
            if not self._expr:
                return
            result = safe_calculate(self._expr)
            self.history_lbl.setText(self._expr + " =")
            self.display.setText(result)
            self._expr    = result if result not in (
                "Erro", "Divisão por zero", "Indefinido",
                "Infinito", "Expressão não permitida",
            ) else ""
            self._new_num = True

        elif key == "±":
            if self._expr.startswith("-"):
                self._expr = self._expr[1:]
            elif self._expr:
                self._expr = "-" + self._expr
            self.display.setText(self._expr or "0")

        else:
            char = SYMBOL_MAP.get(key, key)
            if self._new_num:
                if char in "+-*/":
                    self._new_num = False
                    self._expr   += char
                    self.display.setText(self._expr)
                    return
                self._expr    = ""
                self._new_num = False
            self._expr += char
            self.display.setText(self._expr)


# ─────────────────────────────────────────────────────────────
#  Entry point
# ─────────────────────────────────────────────────────────────
def main():
    # Defence-in-depth: drop dangerous modules from scope
    _BLOCKED = {"os", "subprocess", "socket", "shutil",
                 "importlib", "ctypes", "pty", "nis"}
    for mod in list(sys.modules.keys()):
        if mod in _BLOCKED:
            del sys.modules[mod]

    app = QApplication(sys.argv)
    app.setApplicationName("Calculadora KDE")

    window = CalculatorWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
