from __future__ import annotations

from datetime import datetime
from pathlib import Path

from .compilador import Resultado
from .lexer import Token
from .parser import formatar_arvore

CABECALHO = ["1ª VA de Compiladores — UFAPE", "Analisador léxico e sintático"]


def contar_tokens(tokens: list[Token]) -> int:
    return sum(1 for token in tokens if token.tipo != "EOF")


def formatar_tokens(tokens: list[Token]) -> list[str]:
    linhas = [f"{'Linha':>5}  {'Coluna':>6}  {'Token':<16} Lexema", "-" * 52]
    for token in tokens:
        if token.tipo == "EOF":
            continue
        linhas.append(f"{token.linha:>5}  {token.coluna:>6}  {token.tipo:<16} {token.lexema}")
    linhas.append("")
    linhas.append(f"{contar_tokens(tokens)} tokens.")
    return linhas


def formatar_erros(titulo: str, erros: list[str], fonte: str) -> list[str]:
    linhas_fonte = fonte.splitlines()
    linhas = [titulo]
    for erro in erros:
        linhas.append(f"  {erro}")
        numero = _numero_da_linha(erro)
        if numero is not None and 1 <= numero <= len(linhas_fonte):
            linhas.append(f"    {linhas_fonte[numero - 1].rstrip()}")
    return linhas


def _numero_da_linha(erro: str) -> int | None:
    if not erro.startswith("linha "):
        return None
    inicio = erro.split(":", 1)[0].removeprefix("linha ").strip()
    if inicio.isdigit():
        return int(inicio)
    return None


def gerar_relatorio(caminho: Path, fonte: str, resultado: Resultado) -> list[str]:
    linhas = [
        *CABECALHO,
        f"Arquivo: {caminho}",
        f"Gerado em: {datetime.now():%d/%m/%Y %H:%M:%S}",
        "",
        "Analisador léxico",
    ]
    if resultado.erros_lexicos:
        linhas += formatar_tokens(resultado.tokens)
        linhas.append("")
        linhas += formatar_erros("Erros léxicos:", resultado.erros_lexicos, fonte)
        linhas += ["", "Análise sintática não iniciada."]
        linhas += ["", "Resultado: programa rejeitado (erro léxico)."]
        return linhas

    linhas.append("Análise léxica concluída sem erros.")
    linhas += formatar_tokens(resultado.tokens)
    linhas += ["", "Analisador sintático"]
    if resultado.erros_sintaticos:
        linhas += formatar_erros("Erros:", resultado.erros_sintaticos, fonte)
        linhas += ["", "Resultado: programa rejeitado (erro sintático)."]
        return linhas

    linhas.append("Programa aceito pela gramática.")
    if resultado.arvore is not None:
        linhas += ["", "Árvore sintática:", *formatar_arvore(resultado.arvore)]
    linhas += ["", "Resultado: programa aceito."]
    return linhas


def salvar_relatorio(destino: Path, linhas: list[str]) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text("\n".join(linhas) + "\n", encoding="utf-8")
