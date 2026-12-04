from __future__ import annotations

import sys
from pathlib import Path

from analisador import compilar
from analisador.parser import formatar_arvore
from analisador.relatorio import (
    CABECALHO,
    contar_tokens,
    formatar_erros,
    formatar_tokens,
    gerar_relatorio,
    salvar_relatorio,
)

PASTA_SAIDAS = Path(__file__).resolve().parent / "saidas"


def imprimir(linhas: list[str]) -> None:
    print("\n".join(linhas))


def perguntar_sim_ou_nao(pergunta: str) -> bool:
    while True:
        try:
            resposta = input(pergunta).strip().lower()
        except EOFError:
            print()
            return False
        if resposta in ("s", "sim"):
            return True
        if resposta in ("n", "nao", "não"):
            return False
        print('Responda "s" para sim ou "n" para não.')


def analisar_arquivo(caminho: Path) -> int:
    fonte = caminho.read_text(encoding="utf-8-sig")
    imprimir(CABECALHO)
    print(f"Arquivo: {caminho}")
    print()
    resultado = compilar(fonte)
    codigo = mostrar_no_terminal(fonte, resultado)

    destino = PASTA_SAIDAS / f"{caminho.stem}_saida.txt"
    salvar_relatorio(destino, gerar_relatorio(caminho, fonte, resultado))
    print()
    print(f"Relatório completo salvo em: {destino}")
    return codigo


def mostrar_no_terminal(fonte: str, resultado) -> int:
    print("Analisador léxico")
    if resultado.erros_lexicos:
        imprimir(formatar_tokens(resultado.tokens))
        print()
        imprimir(formatar_erros("Erros léxicos:", resultado.erros_lexicos, fonte))
        print("\nAnálise sintática não iniciada.")
        return 1

    quantidade = contar_tokens(resultado.tokens)
    if perguntar_sim_ou_nao(f"Análise léxica concluída: {quantidade} tokens gerados. Deseja ver os tokens gerados? (s/n) "):
        print()
        imprimir(formatar_tokens(resultado.tokens))
    else:
        print("Análise léxica concluída sem erros.")
    print()

    print("Analisador sintático")
    if resultado.erros_sintaticos:
        imprimir(formatar_erros("Erros:", resultado.erros_sintaticos, fonte))
        return 1

    if resultado.arvore is not None and perguntar_sim_ou_nao(
        "Análise sintática concluída: programa aceito pela gramática. Deseja ver a árvore sintática? (s/n) "
    ):
        print()
        print("Árvore sintática:")
        imprimir(formatar_arvore(resultado.arvore))
    else:
        print("Análise sintática concluída sem erros.")
    return 0


def main(argumentos: list[str] | None = None) -> int:
    if argumentos is None:
        argumentos = sys.argv[1:]
    if len(argumentos) != 1:
        print("Uso: python main.py <arquivo.txt>")
        print("Exemplos:")
        print("  python main.py exemplos/exemplo_aceito.txt")
        print("  python main.py exemplos/exemplo_rejeitado.txt")
        print("  python main.py exemplos/todos_os_itens.txt")
        return 2
    caminho = Path(argumentos[0])
    if not caminho.is_file():
        print(f"Arquivo não encontrado: {caminho}")
        return 2
    try:
        return analisar_arquivo(caminho)
    except UnicodeDecodeError:
        print(f"Não foi possível ler {caminho} como texto UTF-8.")
        return 2


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.exit(main())
