import os
import sys
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

try:
    from PyQt5.QtCore import Qt
    from PyQt5.QtTest import QTest
    from PyQt5.QtWidgets import QApplication, QPushButton
except ImportError:
    QApplication = None


@unittest.skipIf(QApplication is None, "PyQt5 não está instalado")
class Janela(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        from calculadora import CalculatorWindow
        self.janela = CalculatorWindow()
        self.janela.show()

    def test_botoes(self):
        botoes = {b.text(): b for b in self.janela.findChildren(QPushButton)}
        for rotulo in "8×5−4=":
            QTest.mouseClick(botoes[rotulo], Qt.LeftButton)
        self.assertEqual(self.janela.display.text(), "36")
        self.assertEqual(self.janela.history_lbl.text(), "8*5-4 =")

    def test_teclado(self):
        QTest.keyClicks(self.janela, "(1,5+2)*2")
        QTest.keyClick(self.janela, Qt.Key_Return)
        self.assertEqual(self.janela.display.text(), "7")
        QTest.keyClick(self.janela, Qt.Key_F9)
        self.assertEqual(self.janela.display.text(), "-7")
        QTest.keyClick(self.janela, Qt.Key_Escape)
        self.assertEqual(self.janela.display.text(), "0")


if __name__ == "__main__":
    unittest.main()
