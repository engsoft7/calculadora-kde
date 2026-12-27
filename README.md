# 🧮 Calculadora KDE

Uma calculadora simples, segura e bonita para **KDE Neon / Ubuntu**.  
Feita com **Python 3 + PyQt5**, tema Catppuccin Mocha.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)
![PyQt5](https://img.shields.io/badge/PyQt5-5.x-green)
![License](https://img.shields.io/badge/license-MIT-purple)
![Platform](https://img.shields.io/badge/platform-KDE%20Neon%20%7C%20Ubuntu-orange)

---

## 📸 Preview

```
┌─────────────────────────┐
│                 125 + 3 │  ← histórico
│                     128 │  ← display
├──────┬──────┬──────┬────┤
│  C   │  ⌫  │  %  │  ÷ │
│  7   │  8   │  9   │  × │
│  4   │  5   │  6   │  − │
│  1   │  2   │  3   │  + │
│  ±   │  0   │  .   │  = │
└──────┴──────┴──────┴────┘
```

---

## ✨ Funcionalidades

- ➕ Operações: `+` `−` `×` `÷` `%` `^` (o `^` e os parênteses, pelo teclado)
- 💯 `200 + 10 %` dá `220`; entre dois números, `%` é o resto da divisão
- ⌨️ Teclado: números, operadores, `Enter`, `Backspace`, `Esc` limpa, `F9` troca o sinal, `Ctrl+C` copia
- 🔁 Encadeamento de resultados
- 🕓 Histórico da expressão anterior
- ⌫ Backspace caractere a caractere
- ± Inversão de sinal
- 🔒 **Motor matemático seguro** — sem `eval()`, usa AST

---

## 🔒 Segurança

| Camada | Detalhe |
|---|---|
| **Sem `eval()`** | Expressões processadas via `ast.parse()` |
| **Whitelist de nós AST** | Só operações matemáticas básicas permitidas |
| **Whitelist de caracteres** | Apenas números, `+ - * / ^ ( ) . , %` e o `E` de notação científica |
| **Limite de tamanho** | Conta grande demais avisa em vez de travar a janela |
| **Sem I/O** | Não lê nem escreve arquivos |
| **Sem rede** | Nenhuma chamada de rede |

---

## 📦 Instalação

### Opção 1 — Pacote `.deb` (recomendado, dois cliques)

Baixe o `.deb` na página de [Releases](../../releases) e dê dois cliques.

Ou via terminal:
```bash
sudo dpkg -i calculadora-kde_*.deb
sudo apt install -f
```

### Opção 2 — Rodar direto do código fonte

```bash
# 1. Clone o repositório
git clone https://github.com/engsoft7/calculadora-kde.git
cd calculadora-kde

# 2. Instale a dependência
sudo apt install python3-pyqt5

# 3. Execute
python3 src/calculadora.py
```

---

## 🏗️ Build do pacote `.deb`

```bash
chmod +x build.sh
./build.sh
# Gera o .deb com a versão que está em debian/control
```

---

## 🧪 Testes

```bash
python3 -m unittest discover -s testes
```

---

## 📁 Estrutura do projeto

```
calculadora-kde/
├── src/
│   ├── calculadora.py          # Janela
│   └── motor.py                # Contas e digitação, sem Qt
├── testes/
├── assets/
│   └── calculadora-kde.svg     # Ícone do app
├── debian/
│   ├── control                 # Metadados do pacote
│   ├── calculadora-kde.desktop # Atalho no menu KDE
│   └── postinst                # Script pós-instalação
├── build.sh                    # Script para gerar o .deb
├── LICENSE
└── README.md
```

---

## 🛠️ Requisitos

- Python 3.8+
- PyQt5 (`sudo apt install python3-pyqt5`)
- KDE Neon, Ubuntu 20.04+ ou qualquer distro com Qt5

---

## 📄 Licença

MIT © engsoft7
