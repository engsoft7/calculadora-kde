import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from motor import Entrada, calcular  # noqa: E402


def digitar(teclas):
    e = Entrada()
    for t in teclas:
        e.tecla(t)
    return e


class Contas(unittest.TestCase):
    def certo(self, expr, esperado):
        self.assertEqual(calcular(expr), (esperado, True), expr)

    def errado(self, expr, mensagem):
        self.assertEqual(calcular(expr), (mensagem, False), expr)

    def test_basicas(self):
        self.certo("125+3", "128")
        self.certo("2+3*4", "14")
        self.certo("0.1+0.2-0.3", "0")
        self.certo("100/3*3", "100")

    def test_numeros_grandes_nao_perdem_digitos(self):
        self.certo("123456789012/2", "61728394506")
        self.certo("12345678901.55+1", "12345678902.55")

    def test_zero_a_esquerda(self):
        self.certo("05+3", "8")
        self.certo("10.05+007", "17.05")

    def test_porcentagem(self):
        self.certo("200+10%", "220")
        self.certo("100-20-10%", "72")
        self.certo("5*(200+10%)", "1100")
        self.certo("200*10%", "20")
        self.certo("10%", "0.1")
        self.certo("50%3", "2")
        self.certo("-7%3", "2")

    def test_potencia(self):
        self.certo("2^10", "1024")
        self.certo("2^-2", "0.25")

    def test_conta_gigante_nao_trava(self):
        self.errado("9^9^9", "Número grande demais")
        self.errado("9^9^9^9^9", "Número grande demais")

    def test_erros(self):
        self.errado("1/0", "Divisão por zero")
        self.errado("5%0", "Divisão por zero")
        self.errado("0^-1", "Divisão por zero")
        self.errado("(-2)^0.5", "Indefinido")
        self.errado("1e400", "Número grande demais")
        self.errado("2+", "Erro")
        self.errado("(" * 150, "Erro")
        self.errado("__import__", "Caractere inválido")
        self.errado("e", "Erro")
        self.errado("1" * 201, "Expressão muito longa")


class Digitacao(unittest.TestCase):
    def test_conta_e_continua(self):
        e = digitar("10/4=")
        self.assertEqual((e.visor, e.historico), ("2.5", "10/4 ="))
        e.tecla("*")
        e.tecla("2")
        e.tecla("=")
        self.assertEqual(e.visor, "5")

    def test_digito_depois_do_igual_comeca_outra(self):
        self.assertEqual(digitar("2+2=7").visor, "7")

    def test_continua_de_resultado_em_notacao_cientifica(self):
        self.assertEqual(digitar("10^20=/10^19=").visor, "10")

    def test_mensagem_de_erro_nao_vira_conta(self):
        self.assertEqual(digitar("1/0=+3=").visor, "3")

    def test_sinal_e_do_ultimo_numero(self):
        self.assertEqual(digitar("5+3±").visor, "5+-3")
        self.assertEqual(digitar("5+3±=").visor, "2")
        self.assertEqual(digitar("5+3±±").visor, "5+3")
        self.assertEqual(digitar("7±").visor, "-7")
        self.assertEqual(digitar("7±±").visor, "7")

    def test_negativo_ao_quadrado(self):
        self.assertEqual(digitar("3-5=^2=").visor, "4")
        self.assertEqual(digitar("5-3^2=").visor, "-4")

    def test_operador_trocado(self):
        self.assertEqual(digitar("5+*3=").visor, "15")
        self.assertEqual(digitar("5**3=").visor, "15")
        self.assertEqual(digitar("5*-3=").visor, "-15")

    def test_ponto(self):
        self.assertEqual(digitar(".5+.5=").visor, "1")
        self.assertEqual(digitar("1.2.3").visor, "1.23")

    def test_apagar(self):
        self.assertEqual(digitar("12⌫").visor, "1")
        self.assertEqual(digitar("1⌫⌫").visor, "0")
        self.assertEqual(digitar("2+2=⌫").visor, "0")
        self.assertEqual(digitar("2+2=C").historico, "")

    def test_porcentagem_depois_do_igual(self):
        self.assertEqual(digitar("40+10=%=").visor, "0.5")


if __name__ == "__main__":
    unittest.main()
