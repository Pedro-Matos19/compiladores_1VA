# Sintaxe da Linguagem

Especificação completa das regras léxicas, da gramática e dos exemplos de uso da linguagem reconhecida pelo analisador em `analisador/lexer.py` e `analisador/parser.py`.

---

## 1. Regras Léxicas

A linguagem é **sensível a maiúsculas e minúsculas** (*case-sensitive*), ignora espaços em branco (` `, `\t`, `\r`, `\n`) e **não possui comentários**.

### Palavras Reservadas

| Categoria | Palavras | Estilo |
| :--- | :--- | :--- |
| Tipos | `integer`, `boolean` | lowercase |
| Sub-rotinas | `function`, `procedure` | lowercase |
| Condicional | `IF`, `ELSE` | UPPERCASE |
| Repetição | `WHILE` | UPPERCASE |
| Desvio | `BREAK`, `CONTINUE` | UPPERCASE |
| Entrada/Saída e Retorno | `PRINT`, `RETURN` | UPPERCASE |
| Literais booleanos | `True`, `False` | Inicial maiúscula |

### Identificadores e Literais

- **Variável (`VARIAVEL`)**: começa com letra minúscula e contém apenas minúsculas e dígitos (`[a-z][a-z0-9]*`).  
  Exemplos válidos: `x`, `contador`, `nota1`.  
  Exemplos inválidos: `Soma`, `nota_1`, `x-1`.
- **Rotina (`ROTINA`)**: começa com letra maiúscula e contém apenas maiúsculas e dígitos (`[A-Z][A-Z0-9]*`).  
  Exemplos válidos: `SOMA`, `IMPRIME`, `PASSO2`.  
  Exemplos inválidos: `Soma`, `soma`.
- **Número (`NUMERO`)**: sequência de dígitos ASCII (`[0-9]+`). Não há operador unário negativo (`-5`) na sintaxe de fatores; números seguidos imediatamente por letras (ex.: `12a`) geram erro léxico.

### Operadores e Delimitadores

- **Aritméticos**: `+`, `-`, `*`, `/`
- **Relacionais**: `==`, `!=`, `<`, `<=`, `>`, `>=` (o caractere `!` isolado gera erro léxico)
- **Atribuição**: `=`
- **Delimitadores**: `(`, `)`, `{`, `}`, `;`, `,`

---

## 2. Gramática (EBNF)

```ebnf
programa          ::= (declaracao | subrotina | comando)*

declaracao        ::= ("integer" | "boolean") VARIAVEL ["=" expressao] ";"

subrotina         ::= ("function" | "procedure") ROTINA "(" [parametros] ")" "{" corpo "}"
parametros        ::= parametro ("," parametro)*
parametro         ::= ("integer" | "boolean") VARIAVEL
corpo             ::= (declaracao | comando)*

comando           ::= atribuicao
                    | chamada
                    | condicional
                    | enquanto
                    | impressao
                    | retorno
                    | desvio

atribuicao        ::= VARIAVEL "=" expressao ";"
chamada           ::= ROTINA "(" [argumentos] ")" ";"
argumentos        ::= expressao ("," expressao)*

condicional       ::= "IF" "(" expressao ")" "{" corpo "}" ["ELSE" "{" corpo "}"]
enquanto          ::= "WHILE" "(" expressao ")" "{" corpo "}"
impressao         ::= "PRINT" "(" expressao ")" ";"
retorno           ::= "RETURN" expressao ";"
desvio            ::= ("BREAK" | "CONTINUE") ";"

expressao         ::= expressao_simples [op_relacional expressao_simples]
op_relacional     ::= "==" | "!=" | "<" | "<=" | ">" | ">="
expressao_simples ::= termo (("+" | "-") termo)*
termo             ::= fator (("*" | "/") fator)*
fator             ::= NUMERO
                    | "True"
                    | "False"
                    | "(" expressao ")"
                    | VARIAVEL
                    | ROTINA "(" [argumentos] ")"
```

> **Observações da gramática:**
> - Um programa vazio (ou apenas com espaços/quebras de linha) é aceito.
> - Não é permitido declarar `function` ou `procedure` dentro de blocos (`corpo`), apenas no nível principal (`programa`).
> - Todo comando simples e declaração termina obrigatoriamente com `;`.

---

## 3. Construções e Exemplos

### Declaração de Variáveis

Pode incluir inicialização opcional:

```text
integer x;
integer total = 10;
boolean ativo = True;
boolean pronto;
```

### Atribuição

```text
x = 5;
total = x + 2 * 3;
ativo = total >= 10;
```

### Expressões e Precedência

Ordem de precedência (da maior para a menor):

1. Parênteses `(...)`, literais (`NUMERO`, `True`, `False`), variáveis e chamadas de rotina.
2. Multiplicação e divisão (`*`, `/`) — associativos à esquerda.
3. Adição e subtração (`+`, `-`) — associativos à esquerda.
4. Operadores relacionais (`==`, `!=`, `<`, `<=`, `>`, `>=`) — **no máximo um por expressão**.

```text
integer a = (x + y) * 2 / 4;
boolean igual = a == 10;
```

### Condicionais (`IF` e `ELSE`)

Parênteses na condição e chaves nos blocos são obrigatórios. O `ELSE` é opcional:

```text
IF (x > 0) {
    PRINT(x);
}

IF (ativo == True) {
    x = x - 1;
} ELSE {
    x = 0;
}
```

### Repetição (`WHILE`, `BREAK` e `CONTINUE`)

```text
WHILE (x > 0) {
    IF (x == 1) {
        BREAK;
    }
    IF (ativo == False) {
        CONTINUE;
    }
    x = x - 1;
}
```

### Funções e Procedimentos (`function` e `procedure`)

- `function`: define uma rotina que retorna um valor com `RETURN <expressao>;` (obrigatório ter uma expressão no `RETURN`).
- `procedure`: define uma rotina sem retorno explícito.
- Ambas podem ter zero ou mais parâmetros tipados e podem ser chamadas como comando (`ROTINA(...);`). Em expressões, uma rotina também pode ser usada como fator (`x = SOMA(1, 2);`).

```text
function SOMA(integer a, integer b) {
    integer r = a + b;
    RETURN r;
}

function ZERO() {
    RETURN 0;
}

procedure IMPRIME(integer n) {
    PRINT(n);
}

integer res = SOMA(2, ZERO());
IMPRIME(res);
```

### Impressão (`PRINT`)

```text
PRINT(x);
PRINT(42);
PRINT(SOMA(1, 2));
```

---

## 4. Erros Comuns

| Exemplo inválido | Motivo |
| :--- | :--- |
| `integer Soma = 1;` | Identificador mistura maiúscula e minúscula (`VARIAVEL` deve ser só minúscula+dígito). |
| `integer x-1 = 1;` | `-` não faz parte de identificadores. |
| `integer x = 12a;` | Número mal formado (dígitos seguidos de letra). |
| `boolean r = a < b < c;` | Apenas um operador relacional é permitido por expressão. |
| `integer x = -5;` | Não há operador unário `-` na gramática de fatores. |
| `x = soma(1);` | Chamadas exigem nome de rotina em maiúsculas (`ROTINA`). |
| `RETURN 1` | Falta `;` ao final do comando. |
| `IF x > 0 { PRINT(x); }` | Faltam parênteses na condição do `IF`. |
