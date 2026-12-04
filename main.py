from __future__ import annotations

import sys
from pathlib import Path

from analisador import compilar
from analisador.parser import formatar_arvore


def imprimir_tokens(tokens) -> None:
    print(f"{'Linha':>5}  {'Coluna':>6}  {'Token':<16} Lexema")
    print("-" * 52)
    quantidade = 0
    for token in tokens:
        if token.tipo == "EOF":
            continue
        quantidade += 1
        print(f"{token.linha:>5}  {token.coluna:>6}  {token.tipo:<16} {token.lexema}")
    print(f"\n{quantidade} tokens.")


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


def imprimir_erros(titulo: str, erros: list[str], fonte: str) -> None:
    linhas = fonte.splitlines()
    print(titulo)
    for erro in erros:
        print(f"  {erro}")
        numero = _numero_da_linha(erro)
        if numero is not None and 1 <= numero <= len(linhas):
            print(f"    {linhas[numero - 1].rstrip()}")


def _numero_da_linha(erro: str) -> int | None:
    if not erro.startswith("linha "):
        return None
    inicio = erro.split(":", 1)[0].removeprefix("linha ").strip()
    if inicio.isdigit():
        return int(inicio)
    return None


def analisar_arquivo(caminho: Path) -> int:
    fonte = caminho.read_text(encoding="utf-8-sig")
    print("1ª VA de Compiladores — UFAPE")
    print("Analisador léxico e sintático")
    print(f"Arquivo: {caminho}")
    print()
    resultado = compilar(fonte)

    print("Analisador léxico")
    if resultado.erros_lexicos:
        imprimir_tokens(resultado.tokens)
        print()
        imprimir_erros("Erros léxicos:", resultado.erros_lexicos, fonte)
        print("\nAnálise sintática não iniciada.")
        return 1

    quantidade = sum(1 for token in resultado.tokens if token.tipo != "EOF")
    if perguntar_sim_ou_nao(f"Análise léxica concluída: {quantidade} tokens gerados. Deseja ver os tokens gerados? (s/n) "):
        print()
        imprimir_tokens(resultado.tokens)
    else:
        print("Análise léxica concluída sem erros.")
    print()

    print("Analisador sintático")
    if resultado.erros_sintaticos:
        imprimir_erros("Erros:", resultado.erros_sintaticos, fonte)
        return 1

    if resultado.arvore is not None and perguntar_sim_ou_nao(
        "Análise sintática concluída: programa aceito pela gramática. Deseja ver a árvore sintática? (s/n) "
    ):
        print()
        print("Árvore sintática:")
        print("\n".join(formatar_arvore(resultado.arvore)))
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
