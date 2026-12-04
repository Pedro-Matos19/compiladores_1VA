from __future__ import annotations

from .lexer import Token

RELACIONAIS = {"IGUAL_IGUAL", "DIFERENTE", "MENOR", "MENOR_IGUAL", "MAIOR", "MAIOR_IGUAL"}
PRIMEIROS_COMANDO = {"VARIAVEL", "ROTINA", "IF", "WHILE", "PRINT", "RETURN", "BREAK", "CONTINUE"}
PRIMEIROS_FATOR = {"NUMERO", "TRUE", "FALSE", "LPAREN", "VARIAVEL", "ROTINA"}

ESPERADO = {
    "PONTO_VIRGULA": ";",
    "LPAREN": "(",
    "RPAREN": ")",
    "LCHAVE": "{",
    "RCHAVE": "}",
    "IGUAL": "=",
    "VIRGULA": ",",
}


class No:
    def __init__(self, tipo: str, linha: int | None = None, **campos):
        self.tipo = tipo
        self.linha = linha
        self.campos = campos


class Falha:
    """A construção falhou e a mensagem já foi registrada."""


class AnalisadorSintatico:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.i = 0
        self.erros: list[str] = []

    def analisar(self) -> No:
        # <programa> ::= { <declaração> | <sub-rotina> | <comando> }
        return self.programa()

    def atual(self) -> Token:
        return self.tokens[self.i]

    def olhar(self, tipo: str) -> bool:
        return self.atual().tipo == tipo

    def avancar(self) -> Token:
        token = self.atual()
        if token.tipo != "EOF":
            self.i += 1
        return token

    def registrar(self, mensagem: str, token: Token | None = None) -> None:
        origem = token if token is not None else self.atual()
        texto = f"linha {origem.linha}: {mensagem}"
        if texto not in self.erros:
            self.erros.append(texto)

    def _visivel(self, token: Token | None = None) -> str:
        origem = token if token is not None else self.atual()
        if origem.tipo == "EOF":
            return "fim do arquivo"
        return origem.lexema

    def consumir(self, tipo: str, mensagem: str | None = None) -> Token | None:
        if self.olhar(tipo):
            return self.avancar()
        if mensagem is None:
            esperado = ESPERADO.get(tipo, tipo)
            mensagem = f'esperado "{esperado}", encontrado "{self._visivel()}"'
        self.registrar(mensagem)
        return None

    def sincronizar_comando(self) -> None:
        parada = {
            "PONTO_VIRGULA",
            "RCHAVE",
            "EOF",
            "INTEGER",
            "BOOLEAN",
            "FUNCTION",
            "PROCEDURE",
            "IF",
            "ELSE",
            "WHILE",
            "PRINT",
            "RETURN",
            "BREAK",
            "CONTINUE",
        }
        while self.atual().tipo not in parada:
            self.avancar()
        if self.olhar("PONTO_VIRGULA"):
            self.avancar()

    def _encerrar_comando_falho(self) -> None:
        if self.olhar("PONTO_VIRGULA"):
            self.avancar()
        elif self.atual().tipo not in ("RCHAVE", "EOF"):
            self.sincronizar_comando()

    def sincronizar_bloco(self) -> None:
        profundidade = 0
        viu_chave = False
        while not self.olhar("EOF"):
            if self.olhar("LCHAVE"):
                viu_chave = True
                profundidade += 1
                self.avancar()
                continue
            if self.olhar("RCHAVE"):
                self.avancar()
                profundidade -= 1
                if profundidade <= 0:
                    return
                continue
            if (
                profundidade == 0
                and not viu_chave
                and self.atual().tipo in ("FUNCTION", "PROCEDURE", "INTEGER", "BOOLEAN")
            ):
                return
            self.avancar()

    def programa(self) -> No:
        itens: list[No] = []
        while not self.olhar("EOF"):
            inicio = self.i
            tipo = self.atual().tipo
            no: No | None
            if tipo in ("INTEGER", "BOOLEAN"):
                no = self.declaracao()
            elif tipo in ("FUNCTION", "PROCEDURE"):
                no = self.subrotina()
            elif tipo in PRIMEIROS_COMANDO:
                no = self.comando()
            else:
                self.registrar(f'token inesperado "{self._visivel()}"')
                self.avancar()
                continue
            if isinstance(no, No):
                itens.append(no)
            if self.i == inicio:
                self.avancar()
        return No("programa", linha=1, itens=itens)

    def declaracao(self) -> No | None:
        # <declaração> ::= <tipo> <variável> [ = <expressão> ] ;
        tipo = self.avancar()
        if not self.olhar("VARIAVEL"):
            if self.olhar("MENOS"):
                self.registrar('não há "-" no identificador')
            else:
                self.registrar(f'esperado nome de variável, encontrado "{self._visivel()}"')
            self.sincronizar_comando()
            return None
        nome = self.avancar()
        valor = None
        if self.olhar("IGUAL"):
            self.avancar()
            expressao = self.exigir_expressao()
            if not isinstance(expressao, No):
                self._encerrar_comando_falho()
                return None
            valor = expressao
        elif self.olhar("MENOS"):
            self.registrar('não há "-" no identificador')
            self.sincronizar_comando()
            return None
        elif not self.olhar("PONTO_VIRGULA"):
            self.registrar(f'esperado "=" ou ";", encontrado "{self._visivel()}"')
            self.sincronizar_comando()
            return None
        if self.consumir("PONTO_VIRGULA") is None:
            self._encerrar_comando_falho()
            return None
        return No(
            "declaracao",
            linha=tipo.linha,
            tipo_var=tipo.lexema,
            nome=nome.lexema,
            valor=valor,
        )

    def subrotina(self) -> No | None:
        # <sub-rotina> ::= function <rotina> ( <parâmetros> ) '{' <corpo> '}'
        #               | procedure <rotina> ( <parâmetros> ) '{' <corpo> '}'
        especie = self.avancar()
        if not self.olhar("ROTINA"):
            self.registrar(
                f'esperado nome de {especie.lexema} iniciado por letra maiúscula, '
                f'encontrado "{self._visivel()}"'
            )
            self.sincronizar_bloco()
            return None
        nome = self.avancar()
        if self.consumir("LPAREN") is None:
            self.sincronizar_bloco()
            return None
        parametros = self.parametros()
        if parametros is None:
            self.sincronizar_bloco()
            return None
        if self.consumir("RPAREN") is None:
            self.sincronizar_bloco()
            return None
        if self.consumir("LCHAVE") is None:
            self.sincronizar_bloco()
            return None
        corpo = self.corpo()
        if self.consumir("RCHAVE") is None:
            return None
        return No(
            "subrotina",
            linha=especie.linha,
            especie=especie.lexema,
            nome=nome.lexema,
            parametros=parametros,
            corpo=corpo,
        )

    def parametros(self) -> list[No] | None:
        # <parâmetros> ::= [ <parâmetro> { , <parâmetro> } ]
        if self.olhar("RPAREN"):
            return []
        lista: list[No] = []
        while True:
            parametro = self.parametro()
            if parametro is None:
                return None
            lista.append(parametro)
            if self.olhar("VIRGULA"):
                self.avancar()
                continue
            if self.olhar("RPAREN"):
                return lista
            self.registrar('esperado "," ou ")" após o parâmetro')
            return None

    def parametro(self) -> No | None:
        # <parâmetro> ::= <tipo> <variável>
        if self.atual().tipo not in ("INTEGER", "BOOLEAN"):
            self.registrar(
                f'esperado parâmetro (integer ou boolean seguido do nome), encontrado "{self._visivel()}"'
            )
            return None
        tipo = self.avancar()
        if not self.olhar("VARIAVEL"):
            self.registrar(f'esperado nome do parâmetro, encontrado "{self._visivel()}"')
            return None
        nome = self.avancar()
        return No("parametro", linha=tipo.linha, tipo_var=tipo.lexema, nome=nome.lexema)

    def corpo(self) -> list[No]:
        # <corpo> ::= { <declaração> | <comando> }
        itens: list[No] = []
        while self.atual().tipo not in ("RCHAVE", "EOF"):
            inicio = self.i
            tipo = self.atual().tipo
            if tipo in ("INTEGER", "BOOLEAN"):
                no = self.declaracao()
            elif tipo in PRIMEIROS_COMANDO:
                no = self.comando()
            else:
                self.registrar(f'token inesperado "{self._visivel()}"')
                self.avancar()
                continue
            if isinstance(no, No):
                itens.append(no)
            if self.i == inicio:
                self.avancar()
        return itens

    def comando(self) -> No | None:
        # <comando> ::= <atribuição> | <chamada> | <condicional> | <enquanto>
        #             | <impressão> | <retorno> | <desvio>
        tipo = self.atual().tipo
        if tipo == "VARIAVEL":
            return self.atribuicao()
        if tipo == "ROTINA":
            return self.chamada()
        if tipo == "IF":
            return self.condicional()
        if tipo == "WHILE":
            return self.enquanto()
        if tipo == "PRINT":
            return self.impressao()
        if tipo == "RETURN":
            return self.retorno()
        if tipo in ("BREAK", "CONTINUE"):
            return self.desvio()
        self.registrar(f'comando inválido perto de "{self._visivel()}"')
        return None

    def atribuicao(self) -> No | None:
        # <atribuição> ::= <variável> = <expressão> ;
        nome = self.avancar()
        if self.consumir("IGUAL") is None:
            self._encerrar_comando_falho()
            return None
        expressao = self.exigir_expressao()
        if not isinstance(expressao, No):
            self._encerrar_comando_falho()
            return None
        if self.consumir("PONTO_VIRGULA") is None:
            self._encerrar_comando_falho()
            return None
        return No("atribuicao", linha=nome.linha, nome=nome.lexema, valor=expressao)

    def chamada(self) -> No | None:
        # <chamada> ::= <rotina> ( <argumentos> ) ;
        nome = self.avancar()
        chamada = self._chamada_de_rotina(nome)
        if not isinstance(chamada, No):
            self._encerrar_comando_falho()
            return None
        if self.consumir("PONTO_VIRGULA") is None:
            self._encerrar_comando_falho()
            return None
        return chamada

    def argumentos(self) -> list[No] | None:
        # <argumentos> ::= [ <expressão> { , <expressão> } ]
        if self.olhar("RPAREN"):
            return []
        lista: list[No] = []
        while True:
            expressao = self.exigir_expressao()
            if not isinstance(expressao, No):
                return None
            lista.append(expressao)
            if self.olhar("VIRGULA"):
                self.avancar()
                continue
            if self.olhar("RPAREN"):
                return lista
            self.registrar('esperado "," ou ")" na lista de argumentos')
            return None

    def condicional(self) -> No | None:
        # <condicional> ::= IF ( <expressão> ) '{' <corpo> '}' [ ELSE '{' <corpo> '}' ]
        inicio = self.avancar()
        if not self._abrir_bloco_de_condicao():
            return None
        condicao = self.exigir_expressao()
        if not isinstance(condicao, No):
            self._encerrar_comando_falho()
            return None
        if self.consumir("RPAREN") is None:
            self._encerrar_comando_falho()
            return None
        if self.consumir("LCHAVE") is None:
            self.sincronizar_bloco()
            return None
        entao = self.corpo()
        if self.consumir("RCHAVE") is None:
            return None
        senao = None
        if self.olhar("ELSE"):
            self.avancar()
            if self.consumir("LCHAVE") is None:
                self.sincronizar_bloco()
                return None
            senao = self.corpo()
            if self.consumir("RCHAVE") is None:
                return None
        return No("condicional", linha=inicio.linha, condicao=condicao, entao=entao, senao=senao)

    def enquanto(self) -> No | None:
        # <enquanto> ::= WHILE ( <expressão> ) '{' <corpo> '}'
        inicio = self.avancar()
        if not self._abrir_bloco_de_condicao():
            return None
        condicao = self.exigir_expressao()
        if not isinstance(condicao, No):
            self._encerrar_comando_falho()
            return None
        if self.consumir("RPAREN") is None:
            self._encerrar_comando_falho()
            return None
        if self.consumir("LCHAVE") is None:
            self.sincronizar_bloco()
            return None
        corpo = self.corpo()
        if self.consumir("RCHAVE") is None:
            return None
        return No("enquanto", linha=inicio.linha, condicao=condicao, corpo=corpo)

    def _abrir_bloco_de_condicao(self) -> bool:
        if self.consumir("LPAREN") is None:
            self._encerrar_comando_falho()
            return False
        return True

    def impressao(self) -> No | None:
        # <impressão> ::= PRINT ( <expressão> ) ;
        inicio = self.avancar()
        if self.consumir("LPAREN") is None:
            self._encerrar_comando_falho()
            return None
        expressao = self.exigir_expressao()
        if not isinstance(expressao, No):
            self._encerrar_comando_falho()
            return None
        if self.consumir("RPAREN") is None:
            self._encerrar_comando_falho()
            return None
        if self.consumir("PONTO_VIRGULA") is None:
            self._encerrar_comando_falho()
            return None
        return No("impressao", linha=inicio.linha, valor=expressao)

    def retorno(self) -> No | None:
        # <retorno> ::= RETURN <expressão> ;
        inicio = self.avancar()
        expressao = self.exigir_expressao()
        if not isinstance(expressao, No):
            self._encerrar_comando_falho()
            return None
        if self.consumir("PONTO_VIRGULA") is None:
            self._encerrar_comando_falho()
            return None
        return No("retorno", linha=inicio.linha, valor=expressao)

    def desvio(self) -> No | None:
        # <desvio> ::= BREAK ; | CONTINUE ;
        token = self.avancar()
        if self.consumir("PONTO_VIRGULA") is None:
            self._encerrar_comando_falho()
            return None
        return No("desvio", linha=token.linha, comando=token.lexema)

    def exigir_expressao(self) -> No | Falha:
        expressao = self.expressao()
        if expressao is None:
            self.registrar(f'esperado expressão, encontrado "{self._visivel()}"')
            return Falha()
        return expressao

    def expressao(self) -> No | Falha | None:
        # <expressão> ::= <expressão simples> [ <op-rel> <expressão simples> ]
        esquerda = self.expressao_simples()
        if not isinstance(esquerda, No):
            return esquerda
        if self.atual().tipo in RELACIONAIS:
            operador = self.avancar()
            direita = self.expressao_simples()
            if isinstance(direita, Falha):
                return direita
            if not isinstance(direita, No):
                return self._operando_ausente(operador)
            if self.atual().tipo in RELACIONAIS:
                self.registrar(
                    f'operador "{self.atual().lexema}" inesperado. '
                    "Cada expressão aceita apenas um operador relacional"
                )
                return Falha()
            return No(
                "relacional",
                linha=operador.linha,
                op=operador.lexema,
                esquerda=esquerda,
                direita=direita,
            )
        return esquerda

    def expressao_simples(self) -> No | Falha | None:
        # <expressão simples> ::= <termo> { ( + | - ) <termo> }
        no = self.termo()
        if not isinstance(no, No):
            return no
        while self.atual().tipo in ("MAIS", "MENOS"):
            operador = self.avancar()
            direita = self.termo()
            if isinstance(direita, Falha):
                return direita
            if not isinstance(direita, No):
                return self._operando_ausente(operador)
            no = No(
                "aritmetica",
                linha=operador.linha,
                op=operador.lexema,
                esquerda=no,
                direita=direita,
            )
        return no

    def termo(self) -> No | Falha | None:
        # <termo> ::= <fator> { ( * | / ) <fator> }
        no = self.fator()
        if not isinstance(no, No):
            return no
        while self.atual().tipo in ("MULT", "DIV"):
            operador = self.avancar()
            direita = self.fator()
            if isinstance(direita, Falha):
                return direita
            if not isinstance(direita, No):
                return self._operando_ausente(operador)
            no = No(
                "aritmetica",
                linha=operador.linha,
                op=operador.lexema,
                esquerda=no,
                direita=direita,
            )
        return no

    def fator(self) -> No | Falha | None:
        # <fator> ::= <número> | True | False | ( <expressão> ) | <variável>
        #           | <rotina> ( <argumentos> )
        token = self.atual()
        if token.tipo == "NUMERO":
            self.avancar()
            return No("numero", linha=token.linha, valor=token.lexema)
        if token.tipo in ("TRUE", "FALSE"):
            self.avancar()
            return No("booleano", linha=token.linha, valor=token.lexema)
        if token.tipo == "LPAREN":
            self.avancar()
            interna = self.expressao()
            if interna is None:
                self.registrar(f'esperado expressão, encontrado "{self._visivel()}"')
                return Falha()
            if isinstance(interna, Falha):
                return interna
            if self.consumir("RPAREN") is None:
                return Falha()
            return interna
        if token.tipo == "VARIAVEL":
            self.avancar()
            if self.olhar("LPAREN"):
                self.registrar(
                    f'"{token.lexema}" é variável; uma chamada deve usar rotina com letra maiúscula',
                    token,
                )
                return Falha()
            return No("variavel", linha=token.linha, nome=token.lexema)
        if token.tipo == "ROTINA":
            self.avancar()
            return self._chamada_de_rotina(token)
        return None

    def _chamada_de_rotina(self, nome: Token) -> No | Falha:
        if self.consumir("LPAREN") is None:
            return Falha()
        argumentos = self.argumentos()
        if argumentos is None:
            return Falha()
        if self.consumir("RPAREN") is None:
            return Falha()
        return No("chamada", linha=nome.linha, nome=nome.lexema, argumentos=argumentos)

    def _operando_ausente(self, operador: Token) -> Falha:
        mensagem = f'a expressão depois de "{operador.lexema}" está incompleta'
        if self.atual().tipo in ("RCHAVE", "EOF"):
            mensagem += ', e falta o ";"'
        self.registrar(mensagem, operador)
        return Falha()


def texto_condicao(no: No) -> str:
    texto = descrever_expressao(no)
    if texto.startswith("(") and texto.endswith(")"):
        return texto
    return f"({texto})"


def descrever_expressao(no: No) -> str:
    if no.tipo in ("numero", "booleano"):
        return no.campos["valor"]
    if no.tipo == "variavel":
        return no.campos["nome"]
    if no.tipo == "chamada":
        argumentos = ", ".join(descrever_expressao(item) for item in no.campos["argumentos"])
        return f"{no.campos['nome']}({argumentos})"
    if no.tipo in ("aritmetica", "relacional"):
        esquerda = descrever_expressao(no.campos["esquerda"])
        direita = descrever_expressao(no.campos["direita"])
        return f"({esquerda} {no.campos['op']} {direita})"
    return no.tipo


def formatar_arvore(no: No, nivel: int = 0) -> list[str]:
    recuo = "  " * nivel
    if no.tipo == "programa":
        linhas = ["programa"]
        for item in no.campos["itens"]:
            linhas.extend(formatar_arvore(item, 1))
        return linhas
    if no.tipo == "declaracao":
        texto = f"{recuo}declaracao {no.campos['tipo_var']} {no.campos['nome']}"
        if no.campos["valor"] is not None:
            texto += " = " + descrever_expressao(no.campos["valor"])
        return [texto]
    if no.tipo == "subrotina":
        parametros = ", ".join(
            f"{item.campos['tipo_var']} {item.campos['nome']}" for item in no.campos["parametros"]
        )
        linhas = [f"{recuo}{no.campos['especie']} {no.campos['nome']}({parametros})"]
        for item in no.campos["corpo"]:
            linhas.extend(formatar_arvore(item, nivel + 1))
        return linhas
    if no.tipo == "atribuicao":
        return [f"{recuo}atribuicao {no.campos['nome']} = {descrever_expressao(no.campos['valor'])}"]
    if no.tipo == "chamada":
        return [f"{recuo}chamada {descrever_expressao(no)}"]
    if no.tipo == "condicional":
        linhas = [f"{recuo}IF {texto_condicao(no.campos['condicao'])}"]
        for item in no.campos["entao"]:
            linhas.extend(formatar_arvore(item, nivel + 1))
        if no.campos["senao"] is not None:
            linhas.append(f"{recuo}ELSE")
            for item in no.campos["senao"]:
                linhas.extend(formatar_arvore(item, nivel + 1))
        return linhas
    if no.tipo == "enquanto":
        linhas = [f"{recuo}WHILE {texto_condicao(no.campos['condicao'])}"]
        for item in no.campos["corpo"]:
            linhas.extend(formatar_arvore(item, nivel + 1))
        return linhas
    if no.tipo == "impressao":
        return [f"{recuo}PRINT({descrever_expressao(no.campos['valor'])})"]
    if no.tipo == "retorno":
        return [f"{recuo}RETURN {descrever_expressao(no.campos['valor'])}"]
    if no.tipo == "desvio":
        return [f"{recuo}{no.campos['comando']}"]
    return [f"{recuo}{no.tipo}"]
