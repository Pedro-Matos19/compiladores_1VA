# Exemplos de Código — Aceitos e Rejeitados

Coletânea de programas válidos e inválidos na linguagem do projeto, com a explicação de cada erro produzido pelos analisadores léxico e sintático.

---

## Parte 1: Exemplos Aceitos

### 1. Declarações, Expressões Aritméticas e Relacionais

```text
integer a;
integer b = 10;
integer c = (a + b) * 2 / 4;
boolean ok = c >= 5;
```

**Por que é aceito:**  
`a` é declarada sem inicialização; `b`, `c` e `ok` são declaradas com inicialização. Os identificadores seguem o padrão de variável (`[a-z][a-z0-9]*`), os parênteses alteram a precedência normalmente e há apenas um operador relacional (`>=`) na expressão de `ok`.

---

### 2. Condicionais (`IF` e `ELSE`)

```text
boolean flag = True;
integer x = 0;

IF (flag == True) {
    x = 1;
} ELSE {
    x = 2;
}
```

**Por que é aceito:**  
A condição está entre parênteses `(...)`, os blocos usam chaves `{ ... }` e os comandos internos terminam com `;`.

---

### 3. Laço `WHILE` com `BREAK` e `CONTINUE`

```text
integer n = 5;

WHILE (n > 0) {
    IF (n == 2) {
        BREAK;
    }
    n = n - 1;
    CONTINUE;
}
```

**Por que é aceito:**  
`WHILE` recebe uma expressão relacional entre parênteses e um bloco com comandos válidos, incluindo `BREAK;` e `CONTINUE;`.

---

### 4. Funções, Procedimentos e `PRINT`

```text
function DOBRO(integer x) {
    RETURN x * 2;
}

procedure MOSTRA(integer v) {
    PRINT(v);
}

integer r = DOBRO(3);
MOSTRA(r);
```

**Por que é aceito:**  
As rotinas `DOBRO` e `MOSTRA` estão no nível principal do programa, possuem nomes em maiúsculas (`ROTINA`), parâmetros tipados (`integer`), `RETURN` com expressão na `function` e chamadas válidas tanto em atribuição quanto como comando isolado.

---

### 5. Programa Completo (`exemplos/exemplo_aceito.txt`)

O arquivo [`exemplos/exemplo_aceito.txt`](exemplos/exemplo_aceito.txt) combina todas as construções acima (funções e procedimentos com e sem parâmetros, precedência `*` sobre `+`, `IF`/`ELSE`, `WHILE`, `BREAK`, `CONTINUE`, `PRINT` e `RETURN`) e é aceito sem erros.

---

## Parte 2: Exemplos que Falham — Erros Léxicos

Quando ocorre um erro léxico, a análise sintática **não é iniciada**.

### 1. Identificador misturando maiúscula e minúscula

```text
integer Soma = 1;
```

- **Erro:** `linha 1: identificador inválido "Soma". Variável começa com minúscula; rotina só tem maiúsculas e dígitos`
- **Motivo:** Na linguagem, variáveis devem conter apenas minúsculas e dígitos (`[a-z][a-z0-9]*`), e rotinas apenas maiúsculas e dígitos (`[A-Z][A-Z0-9]*`). Misturar os dois padrões não é permitido.

---

### 2. Número seguido de letra

```text
integer x = 12a;
```

- **Erro:** `linha 1: número mal formado "12a"`
- **Motivo:** Um literal numérico não pode ser seguido imediatamente por letras sem separação por operador ou espaço.

---

### 3. Caractere inválido (`@`)

```text
integer x = 1 @ 2;
```

- **Erro:** `linha 1: caractere inválido "@"`
- **Motivo:** `@` não pertence ao alfabeto de operadores nem de delimitadores da linguagem.

---

### 4. Operador `!` isolado

```text
boolean ok = !flag;
```

- **Erro:** `linha 1: caractere inválido "!" (o operador diferente é "!=")`
- **Motivo:** A linguagem não possui operador lógico unário `!`; o caractere `!` só é válido como parte do operador relacional `!=`.

---

## Parte 3: Exemplos que Falham — Erros Sintáticos

### 1. Hífen em identificador e expressão incompleta (`exemplos/exemplo_rejeitado.txt`)

```text
integer x-1 = 1;
function SOMA(integer a) {
RETURN a +
}
```

- **Erros:**
  - `linha 1: não há "-" no identificador`
  - `linha 3: a expressão depois de "+" está incompleta, e falta o ";"`
- **Motivo:** Na linha 1, o léxico separa `x`, `-` e `1`, e o parser rejeita `-` após o nome da variável. Na linha 3, o operador `+` não tem operando direito e o comando `RETURN` fecha no `}` sem `;`.

---

### 2. Mais de um operador relacional na mesma expressão

```text
boolean r = a < b < c;
```

- **Erro:** `linha 1: operador "<" inesperado. Cada expressão aceita apenas um operador relacional`
- **Motivo:** A regra `expressao ::= expressao_simples [op_relacional expressao_simples]` permite no máximo uma comparação por expressão.

---

### 3. Falta de ponto e vírgula (`;`)

```text
function SOMA(integer a) {
    RETURN a
}
```

- **Erro:** `linha 3: esperado ";", encontrado "}"`
- **Motivo:** Todo comando simples (`RETURN`, `PRINT`, `BREAK`, `CONTINUE`, atribuição, chamada e declaração) deve terminar obrigatoriamente com `;`.

---

### 4. Chamada de rotina usando nome em minúscula

```text
integer x = soma(1);
```

- **Erro:** `linha 1: "soma" é variável; uma chamada deve usar rotina com letra maiúscula`
- **Motivo:** `soma` é tokenizado como `VARIAVEL`. Ao encontrar `(` logo em seguida, o parser identifica que se trata de uma tentativa de chamada inválida para variável.

---

### 5. `IF` sem parênteses na condição

```text
IF flag {
    PRINT(1);
}
```

- **Erro:** `linha 1: esperado "(", encontrado "flag"` (seguido de erro de sincronização na chave `}`)
- **Motivo:** A gramática exige parênteses ao redor da condição: `IF (flag) { ... }`.

---

### 6. Sub-rotina declarada dentro de um bloco

```text
IF (flag) {
    procedure P() {}
}
```

- **Erro:** `linha 2: token inesperado "procedure"` (e erros decorrentes na sincronização do bloco)
- **Motivo:** A produção `corpo` aceita apenas declarações de variáveis (`integer`/`boolean`) e comandos; `function` e `procedure` só podem ser declaradas no nível principal do programa.

---

### 7. Operador unário negativo (`-`)

```text
integer x = -5;
```

- **Erro:** `linha 1: esperado expressão, encontrado "-"`
- **Motivo:** O operador `-` existe apenas como subtração binária (`a - b`), não como sinal negativo antes de um fator.
