from __future__ import annotations

import re

"""aqui a gente define palavras reservadas"""
RESERVADAS = {
    "integer": "INTEGER",
    "boolean": "BOOLEAN",
    "function": "FUNCTION",
    "procedure": "PROCEDURE",
    "IF": "IF",
    "ELSE": "ELSE",
    "WHILE": "WHILE",
    "PRINT": "PRINT",
    "RETURN": "RETURN",
    "BREAK": "BREAK",
    "CONTINUE": "CONTINUE",
    "True": "TRUE",
    "False": "FALSE",
}

COMPOSTOS = {
    "==": "IGUAL_IGUAL",
    "!=": "DIFERENTE",
    "<=": "MENOR_IGUAL",
    ">=": "MAIOR_IGUAL",
}

SIMPLES = {
    "=": "IGUAL",
    "<": "MENOR",
    ">": "MAIOR",
    "+": "MAIS",
    "-": "MENOS",
    "*": "MULT",
    "/": "DIV",
    "(": "LPAREN",
    ")": "RPAREN",
    "{": "LCHAVE",
    "}": "RCHAVE",
    ";": "PONTO_VIRGULA",
    ",": "VIRGULA",
}

ESPACOS = set(" \t\r\n")


class Token:
    def __init__(self, tipo: str, lexema: str, linha: int, coluna: int):
        self.tipo = tipo
        self.lexema = lexema
        self.linha = linha
        self.coluna = coluna

    def __repr__(self) -> str:
        return f"Token({self.tipo}, {self.lexema!r}, linha={self.linha}, coluna={self.coluna})"


class AnalisadorLexico:
    def __init__(self, fonte: str):
        self.fonte = fonte
        self.l_fonte = len(fonte)
        self.i = 0
        self.linha = 1
        self.coluna = 1
        self.erros: list[str] = []

    def tokenizar(self) -> tuple[list[Token], list[str]]:
        tokens: list[Token] = []
        while not self._fim():
            self._pular_espacos()
            if self._fim():
                break
            caractere = self._caractere()
            if caractere.isascii() and caractere.isalpha():
                token = self._ler_palavra()
            elif caractere.isascii() and caractere.isdigit():
                token = self._ler_numero()
            else:
                token = self._ler_simbolo()
            if token is not None:
                tokens.append(token)
        tokens.append(Token("EOF", "EOF", self.linha, self.coluna))
        return tokens, self.erros

    def _fim(self) -> bool:
        return self.i >= self.l_fonte

    def _caractere(self) -> str:
        if self._fim():
            return ""
        return self.fonte[self.i]

    def _seguinte(self) -> str:
        if self.i + 1 >= self.l_fonte:
            return ""
        return self.fonte[self.i + 1]

    def _avancar(self) -> str:
        caractere = self._caractere()
        self.i += 1
        if caractere == "\n":
            self.linha += 1
            self.coluna = 1
        else:
            self.coluna += 1
        return caractere

    def _pular_espacos(self) -> None:
        while not self._fim() and self._caractere() in ESPACOS:
            self._avancar()

    def _ler_palavra(self) -> Token | None:
        linha, coluna = self.linha, self.coluna
        caracteres: list[str] = []
        while not self._fim():
            caractere = self._caractere()
            if caractere.isascii() and caractere.isalnum():
                caracteres.append(caractere)
                self._avancar()
            else:
                break
        lexema = "".join(caracteres)
        if lexema in RESERVADAS:
            return Token(RESERVADAS[lexema], lexema, linha, coluna)
        if re.fullmatch(r"[a-z][a-z0-9]*", lexema):
            return Token("VARIAVEL", lexema, linha, coluna)
        if re.fullmatch(r"[A-Z][A-Z0-9]*", lexema):
            return Token("ROTINA", lexema, linha, coluna)
        self.erros.append(
            f'linha {linha}: identificador inválido "{lexema}". '
            "Variável começa com minúscula; rotina só tem maiúsculas e dígitos"
        )
        return None

    def _ler_numero(self) -> Token | None:
        linha, coluna = self.linha, self.coluna
        caracteres: list[str] = []
        while not self._fim() and self._caractere().isascii() and self._caractere().isdigit():
            caracteres.append(self._caractere())
            self._avancar()
        if not self._fim() and self._caractere().isascii() and self._caractere().isalpha():
            while not self._fim() and self._caractere().isascii() and self._caractere().isalnum():
                caracteres.append(self._caractere())
                self._avancar()
            self.erros.append(f'linha {linha}: número mal formado "{"".join(caracteres)}"')
            return None
        return Token("NUMERO", "".join(caracteres), linha, coluna)

    def _ler_simbolo(self) -> Token | None:
        linha, coluna = self.linha, self.coluna
        caractere = self._caractere()
        par = caractere + self._seguinte()
        if par in COMPOSTOS:
            self._avancar()
            self._avancar()
            return Token(COMPOSTOS[par], par, linha, coluna)
        if caractere in SIMPLES:
            self._avancar()
            return Token(SIMPLES[caractere], caractere, linha, coluna)
        if caractere == "!":
            self._avancar()
            self.erros.append(f'linha {linha}: caractere inválido "!" (o operador diferente é "!=")')
            return None
        self.erros.append(f'linha {linha}: caractere inválido "{caractere}"')
        self._avancar()
        return None
