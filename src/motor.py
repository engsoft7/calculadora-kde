"""
Motor da calculadora: faz as contas e cuida do que foi digitado.

Não depende do Qt, então pode ser testado sozinho. Não usa eval(): a
expressão vira uma árvore (AST) e só os nós de matemática são aceitos.
"""

import ast
import re
from decimal import Decimal, DivisionByZero, InvalidOperation, Overflow, localcontext

MAX_EXPR_LEN = 200
ALLOWED_CHARS = set("0123456789+-*/^().,%eE \t")

# Dígitos mostrados. As contas usam mais, para o arredondamento não aparecer.
DIGITOS = 15

_NUMERO = r"(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?"
_PORCENTO = re.compile(rf"({_NUMERO})%(?=$|[+\-*/^)%])")
_ULTIMO_NUMERO = re.compile(rf"{_NUMERO}%?$")


def _resto(a, b):
    """Resto com o sinal do divisor, como no Python."""
    r = a % b
    return r + b if r and (r < 0) != (b < 0) else r


_BINARIOS = {
    ast.Add: lambda a, b: a + b,
    ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b,
    ast.Div: lambda a, b: a / b,
    ast.Mod: _resto,
    ast.Pow: lambda a, b: a ** b,
}
_UNARIOS = {ast.USub: lambda a: -a, ast.UAdd: lambda a: a}


def _avaliar(no):
    if isinstance(no, ast.Constant) and type(no.value) in (int, float):
        return Decimal(str(no.value))
    if isinstance(no, ast.BinOp) and type(no.op) in _BINARIOS:
        a, b = _avaliar(no.left), _avaliar(no.right)
        if b == 0 and isinstance(no.op, (ast.Div, ast.Mod)):
            raise ZeroDivisionError
        if a == 0 and b == 0 and isinstance(no.op, ast.Pow):
            return Decimal(1)
        if a == 0 and b < 0 and isinstance(no.op, ast.Pow):
            raise ZeroDivisionError
        return _BINARIOS[type(no.op)](a, b)
    if isinstance(no, ast.UnaryOp) and type(no.op) in _UNARIOS:
        return _UNARIOS[type(no.op)](_avaliar(no.operand))
    raise ValueError("nó não permitido")


def _abrir_porcentagens(expr):
    """
    Troca 10% por 10/100. Depois de + ou -, é a porcentagem do que vem
    antes: 200+10% dá 220. Entre dois números, % continua sendo o resto.
    """
    while True:
        m = _PORCENTO.search(expr)
        if not m:
            return expr
        antes, numero, depois = expr[:m.start()], m.group(1), expr[m.end():]
        troca = f"({numero}/100)"
        if len(antes) > 1 and antes[-1] in "+-" and antes[-2] not in "+-*/^(%":
            # volta até o parêntese que ainda está aberto
            nivel, i = 0, len(antes) - 2
            while i >= 0:
                if antes[i] == ")":
                    nivel += 1
                elif antes[i] == "(":
                    if nivel == 0:
                        break
                    nivel -= 1
                i -= 1
            troca = f"(({antes[i + 1:-1]})*{numero}/100)"
        expr = antes + troca + depois


def _formatar(valor):
    if valor == 0:
        return "0"
    with localcontext() as ctx:
        ctx.prec = DIGITOS
        valor = (+valor).normalize()
    if -7 <= valor.adjusted() < DIGITOS:
        return f"{valor:f}"
    return str(valor)


def calcular(expr):
    """Devolve (texto, deu_certo)."""
    expr = re.sub(r"\s", "", expr).replace(",", ".")
    if len(expr) > MAX_EXPR_LEN:
        return "Expressão muito longa", False
    if not all(c in ALLOWED_CHARS for c in expr):
        return "Caractere inválido", False

    # O Python recusa zeros à esquerda, como em 05
    expr = re.sub(r"(?<![\d.eE])0+(?=\d)", "", expr)
    try:
        arvore = ast.parse(_abrir_porcentagens(expr).replace("^", "**"), mode="eval")
        with localcontext() as ctx:
            ctx.prec = 34
            # Trava a conta que ficaria grande demais em vez de congelar a tela
            ctx.Emax, ctx.Emin = 9999, -9999
            valor = _avaliar(arvore.body)
            if not valor.is_finite():
                return "Número grande demais", False
            return _formatar(valor), True
    except (ZeroDivisionError, DivisionByZero):
        return "Divisão por zero", False
    except Overflow:
        return "Número grande demais", False
    except InvalidOperation:
        return "Indefinido", False
    except (ValueError, SyntaxError, TypeError, RecursionError, MemoryError):
        return "Erro", False


class Entrada:
    """O que foi digitado até agora e o que aparece na tela."""

    def __init__(self):
        self.limpar()

    def limpar(self):
        self.expr = ""
        self.visor = "0"
        self.historico = ""
        self._pronto = False  # True depois do =, até a próxima tecla

    def tecla(self, t):
        if t == "C":
            self.limpar()
            return
        if t == "=":
            self._igual()
            return
        if t == "⌫":
            self.expr = "" if self._pronto else self.expr[:-1]
        elif t == "±":
            self._trocar_sinal()
        elif t in "0123456789":
            self._base_nova()
            if not self.expr.endswith(("%", ")")):
                self.expr += t
        elif t == ".":
            self._ponto()
        elif t in "()":
            self._base_nova(t == "(")
            self.expr += t
        elif t in "+-*/^%":
            self._operador(t)
        else:
            return
        self._pronto = False
        self.visor = self.expr or "0"

    def _base_nova(self, vale=True):
        if self._pronto and vale:
            self.expr = ""

    def _igual(self):
        if not self.expr:
            return
        texto, certo = calcular(self.expr)
        self.historico = self.expr + " ="
        self.visor = texto
        self.expr = texto if certo else ""
        self._pronto = True

    def _ponto(self):
        self._base_nova()
        m = _ULTIMO_NUMERO.search(self.expr)
        if m and ("." in m.group() or "%" in m.group()):
            return
        self.expr += "." if m else "0."

    def _operador(self, op):
        if not self.expr:
            self.expr = "-" if op == "-" else "0" + op
            return
        if self.expr == "-":
            return
        # Menos depois de × ÷ ^ é sinal do próximo número
        if op == "-" and self.expr[-1] in "*/^(":
            self.expr += op
            return
        if self.expr[-1] == "(":
            return
        if self.expr[-1] in "+-*/^":
            self.expr = self.expr.rstrip("+-*/^") or "0"
        if op == "^":
            m = _ULTIMO_NUMERO.search(self.expr)
            if m and self._tem_sinal(m.start()):
                i = m.start() - 1
                self.expr = f"{self.expr[:i]}({self.expr[i:]})"
        if not (op == "%" and self.expr.endswith("%")):
            self.expr += op

    def _tem_sinal(self, i):
        """O número que começa em i tem um menos que é sinal, e não conta."""
        return i > 0 and self.expr[i - 1] == "-" and (i == 1 or self.expr[i - 2] in "+-*/^(")

    def _trocar_sinal(self):
        m = _ULTIMO_NUMERO.search(self.expr)
        if not m:
            return
        i = m.start()
        if self._tem_sinal(i):
            self.expr = self.expr[:i - 1] + self.expr[i:]
        else:
            self.expr = self.expr[:i] + "-" + self.expr[i:]
