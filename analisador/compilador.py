from __future__ import annotations

from .lexer import AnalisadorLexico, Token
from .parser import AnalisadorSintatico, No


class Resultado:
    def __init__(
        self,
        tokens: list[Token],
        arvore: No | None,
        erros_lexicos: list[str],
        erros_sintaticos: list[str],
    ):
        self.tokens = tokens
        self.arvore = arvore
        self.erros_lexicos = erros_lexicos
        self.erros_sintaticos = erros_sintaticos

    @property
    def ok(self) -> bool:
        return not self.erros_lexicos and not self.erros_sintaticos


def compilar(fonte: str) -> Resultado:
    tokens, erros_lexicos = AnalisadorLexico(fonte).tokenizar()
    if erros_lexicos:
        return Resultado(tokens, None, erros_lexicos, [])
    analisador = AnalisadorSintatico(tokens)
    arvore = analisador.analisar()
    return Resultado(tokens, arvore, [], analisador.erros)
