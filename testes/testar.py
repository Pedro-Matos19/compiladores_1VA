"""Testes do analisador léxico e do analisador sintático."""

from __future__ import annotations

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from analisador import compilar
from analisador.parser import descrever_expressao, formatar_arvore

FALHAS = 0
PASSOS = 0


def verificar(nome: str, condicao: bool, detalhe: str = "") -> None:
    global FALHAS, PASSOS
    PASSOS += 1
    if condicao:
        print(f"  ok  {nome}")
        return
    FALHAS += 1
    print(f"  FALHOU  {nome}")
    if detalhe:
        print(detalhe)


def expressao_de(fonte: str) -> str:
    resultado = compilar(fonte)
    if not resultado.ok or resultado.arvore is None:
        return "ERRO: " + " | ".join(resultado.erros_lexicos + resultado.erros_sintaticos)
    declaracao = resultado.arvore.campos["itens"][0]
    return descrever_expressao(declaracao.campos["valor"])


def arvore(fonte: str) -> str:
    resultado = compilar(fonte)
    if not resultado.ok or resultado.arvore is None:
        return "ERRO: " + " | ".join(resultado.erros_lexicos + resultado.erros_sintaticos)
    return "\n".join(formatar_arvore(resultado.arvore))


def testar_exemplos() -> None:
    aceito = (RAIZ / "exemplos" / "exemplo_aceito.txt").read_text(encoding="utf-8")
    resultado = compilar(aceito)
    verificar(
        "exemplo aceito não tem erros",
        resultado.ok,
        "\n".join(resultado.erros_lexicos + resultado.erros_sintaticos),
    )
    texto = arvore(aceito)
    verificar("precedência de * sobre +", "declaracao integer r = (a + (b * 2))" in texto, texto)
    verificar("função com parâmetros", "function SOMA(integer a, integer b)" in texto, texto)
    verificar("função sem parâmetros", "function ZERO()" in texto, texto)
    verificar("procedimento com parâmetro", "procedure IMPRIME(integer n)" in texto, texto)
    verificar("procedimento sem parâmetro", "procedure LINHA()" in texto, texto)
    verificar("if e else", "IF (flag == True)" in texto and "ELSE" in texto, texto)
    verificar("while, break e continue", "WHILE (x > 0)" in texto and "BREAK" in texto and "CONTINUE" in texto, texto)
    verificar("print de variável e de constante", "PRINT(n)" in texto and "PRINT(10)" in texto, texto)
    verificar("chamada de função em expressão", "atribuicao x = SOMA(x, 2)" in texto, texto)
    verificar("retorno", "RETURN r" in texto and "RETURN 0" in texto, texto)

    rejeitado = (RAIZ / "exemplos" / "exemplo_rejeitado.txt").read_text(encoding="utf-8")
    resultado = compilar(rejeitado)
    esperado = [
        'linha 1: não há "-" no identificador',
        'linha 3: a expressão depois de "+" está incompleta, e falta o ";"',
    ]
    verificar(
        "exemplo rejeitado aponta os dois erros da gramática",
        resultado.erros_sintaticos == esperado,
        "obtido:\n" + "\n".join(resultado.erros_sintaticos),
    )

    completo = (RAIZ / "exemplos" / "todos_os_itens.txt").read_text(encoding="utf-8")
    resultado = compilar(completo)
    verificar(
        "programa com todos os itens da 1ª VA",
        resultado.ok,
        "\n".join(resultado.erros_lexicos + resultado.erros_sintaticos),
    )
    texto = "\n".join(formatar_arvore(resultado.arvore)) if resultado.arvore else ""
    verificar("divisão e parênteses", "(((a + x) * y) / 4)" in texto, texto)
    verificar("todos os relacionais", all(op in texto for op in ("==", "!=", "<", "<=", ">", ">=")), texto)
    verificar("declaração sem inicialização", "declaracao integer semvalor" in texto, texto)
    verificar("if sem else", "IF (ok)" in texto, texto)


def testar_expressoes() -> None:
    verificar("soma e produto", expressao_de("integer r = a + b * 2;") == "(a + (b * 2))")
    verificar("subtração associativa à esquerda", expressao_de("integer r = a - b - c;") == "((a - b) - c)")
    verificar("multiplicação e divisão", expressao_de("integer r = a * b / c;") == "((a * b) / c)")
    verificar("parênteses mudam a precedência", expressao_de("integer r = (a + b) * c;") == "((a + b) * c)")
    verificar("relacional depois da soma", expressao_de("boolean r = a + b < c;") == "((a + b) < c)")
    verificar("produto no lado direito do relacional", expressao_de("boolean r = a < b + c;") == "(a < (b + c))")
    verificar("sem espaços", expressao_de("integer r=a+b*2;") == "(a + (b * 2))")
    verificar(
        "um relacional por expressão",
        "apenas um operador relacional" in expressao_de("boolean r = a < b < c;"),
    )


def testar_lexico() -> None:
    fonte = "integer x = 1;\nflag = x >= 1;\nIF (flag == True) {\n}\n"
    resultado = compilar(fonte)
    tipos = [(token.tipo, token.lexema) for token in resultado.tokens if token.tipo != "EOF"]
    verificar(
        "maior casamento de >= e ==",
        ("MAIOR_IGUAL", ">=") in tipos and ("IGUAL_IGUAL", "==") in tipos and ("IGUAL", "=") in tipos,
        str(tipos),
    )
    verificar("True é palavra reservada", ("TRUE", "True") in tipos, str(tipos))
    verificar("x é variável e não rotina", ("VARIAVEL", "x") in tipos, str(tipos))

    invalido = compilar("integer Soma = 1;")
    verificar(
        "Soma não é variável nem rotina",
        any("identificador inválido" in erro for erro in invalido.erros_lexicos),
        str(invalido.erros_lexicos),
    )
    numero = compilar("integer x = 12a;")
    verificar(
        "número seguido de letra",
        any("número mal formado" in erro for erro in numero.erros_lexicos),
        str(numero.erros_lexicos),
    )
    simbolo = compilar("integer x = 1 @ 2;")
    verificar(
        "caractere inválido",
        any('caractere inválido "@"' in erro for erro in simbolo.erros_lexicos),
        str(simbolo.erros_lexicos),
    )
    rotina = compilar("integer x = SOMA2(1);")
    verificar("rotina com dígito", rotina.ok, str(rotina.erros_sintaticos + rotina.erros_lexicos))


def testar_comandos() -> None:
    fonte = """
integer n;
boolean flag;
function NADA() {
    RETURN 1;
}
procedure VAZIO() {
}
n = NADA();
VAZIO();
IF (flag) {
    PRINT(n);
}
IF (n != 0) {
    PRINT(1);
} ELSE {
    PRINT(0);
}
WHILE (n > 0) {
    IF (n == 1) {
        BREAK;
    }
    n = n - 1;
    CONTINUE;
}
"""
    resultado = compilar(fonte)
    verificar("construções isoladas", resultado.ok, "\n".join(resultado.erros_lexicos + resultado.erros_sintaticos))
    vazio = compilar("   \n\n")
    verificar("programa vazio é aceito pela BNF", vazio.ok, str(vazio.erros_sintaticos))
    faltou = compilar("function SOMA(integer a) {\nRETURN 1\n}\n")
    verificar(
        "return sem ponto e vírgula",
        any('esperado ";"' in erro for erro in faltou.erros_sintaticos),
        str(faltou.erros_sintaticos),
    )


def main() -> int:
    print("Exemplos")
    testar_exemplos()
    print("Expressões")
    testar_expressoes()
    print("Léxico")
    testar_lexico()
    print("Comandos")
    testar_comandos()
    print()
    print(f"{PASSOS - FALHAS} de {PASSOS} testes passaram.")
    return 1 if FALHAS else 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.exit(main())
