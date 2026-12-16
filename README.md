# Analisador Léxico e Sintático — 1ª VA de Compiladores (UFAPE)

Projeto em Python que implementa um **analisador léxico** e um **analisador sintático descendente recursivo** para uma linguagem imperativa simples, com geração de árvore sintática, detecção de erros e exportação de relatório em texto.

---

## Estrutura do Projeto

```text
compiladores_1VA/
├── main.py
├── .gitignore
├── analisador/
│   ├── __init__.py
│   ├── compilador.py
│   ├── lexer.py
│   ├── parser.py
│   └── relatorio.py
├── exemplos/
│   ├── exemplo_aceito.txt
│   └── exemplo_rejeitado.txt
└── testes/
    └── testar.py
```

---

## Explicação dos Arquivos

### Raiz do projeto

- **`main.py`**  
  Ponto de entrada da linha de comando (CLI). Lê um arquivo `.txt` em UTF-8, executa `compilar(fonte)`, conduz um fluxo interativo no terminal perguntando se o usuário deseja visualizar os tokens gerados e a árvore sintática, exibe eventuais erros léxicos ou sintáticos com a linha correspondente do código-fonte e salva o relatório completo em `saidas/<nome_do_arquivo>_saida.txt`.  
  Códigos de saída:
  - `0`: programa aceito sem erros.
  - `1`: programa rejeitado por erro léxico ou sintático.
  - `2`: erro de uso (argumentos inválidos, arquivo não encontrado ou erro de decodificação UTF-8).

- **`.gitignore`**  
  Ignora caches Python (`__pycache__/`, `*.pyc`), ambiente virtual (`.venv/`) e a pasta de relatórios gerados (`saidas/`).

---

### Pacote `analisador/`

- **`analisador/__init__.py`**  
  Expõe a API pública do pacote: `compilar` e `Resultado`.

- **`analisador/compilador.py`**  
  Orquestra as duas fases da análise por meio da função `compilar(fonte: str) -> Resultado`:
  1. Executa `AnalisadorLexico(fonte).tokenizar()`. Se houver erros léxicos, interrompe antes da análise sintática.
  2. Caso contrário, executa `AnalisadorSintatico(tokens).analisar()` e retorna um objeto `Resultado` contendo `tokens`, `arvore`, `erros_lexicos`, `erros_sintaticos` e a propriedade booleana `ok`.

- **`analisador/lexer.py`**  
  Implementa a classe `Token` (`tipo`, `lexema`, `linha`, `coluna`) e o `AnalisadorLexico`:
  - **Palavras reservadas**: `integer`, `boolean`, `function`, `procedure`, `IF`, `ELSE`, `WHILE`, `PRINT`, `RETURN`, `BREAK`, `CONTINUE`, `True`, `False`.
  - **Identificadores**:
    - `VARIAVEL`: começa com letra minúscula e contém apenas minúsculas e dígitos (`[a-z][a-z0-9]*`).
    - `ROTINA`: começa com letra maiúscula e contém apenas maiúsculas e dígitos (`[A-Z][A-Z0-9]*`).
    - Misturas fora desse padrão geram erro léxico de identificador inválido.
  - **Números**: sequências de dígitos ASCII (`NUMERO`). Números seguidos imediatamente por letras (ex.: `12a`) geram erro de número mal formado.
  - **Operadores e delimitadores**:
    - Compostos: `==`, `!=`, `<=`, `>=`.
    - Simples: `=`, `<`, `>`, `+`, `-`, `*`, `/`, `(`, `)`, `{`, `}`, `;`, `,`.
  - Adiciona um token `EOF` ao final da lista.

- **`analisador/parser.py`**  
  Implementa a representação da árvore (`No`), o `AnalisadorSintatico` (com recuperação/sincronização de erros em comandos e blocos) e os formatadores `descrever_expressao` e `formatar_arvore`:
  - **Estrutura do programa**: sequência de declarações (`integer` / `boolean`), sub-rotinas (`function` / `procedure`) e comandos.
  - **Comandos suportados**: atribuição, chamada de rotina, `IF` / `ELSE`, `WHILE`, `PRINT(...)`, `RETURN ...;`, `BREAK;`, `CONTINUE;`.
  - **Expressões e precedência**:
    1. Fatores: números, `True`, `False`, variáveis, chamadas de função e expressões entre parênteses `(...)`.
    2. Multiplicação e divisão (`*`, `/`), associativas à esquerda.
    3. Adição e subtração (`+`, `-`), associativas à esquerda.
    4. Operadores relacionais (`==`, `!=`, `<`, `<=`, `>`, `>=`), permitindo no máximo um operador relacional por expressão.

- **`analisador/relatorio.py`**  
  Utilitários para formatação e persistência de relatórios:
  - `contar_tokens`: conta os tokens excluindo `EOF`.
  - `formatar_tokens`: gera tabela com linha, coluna, tipo do token e lexema.
  - `formatar_erros`: lista os erros junto com o trecho da linha correspondente no código-fonte.
  - `gerar_relatorio` e `salvar_relatorio`: montam o relatório completo (com data/hora, tokens, erros ou árvore sintática) e gravam em disco.

---

### Exemplos (`exemplos/`)

- **`exemplos/exemplo_aceito.txt`**  
  Programa válido que exercita declarações (`integer`, `boolean`), `function` e `procedure` (com e sem parâmetros), `RETURN`, `PRINT`, chamadas de rotina, operadores aritméticos e relacionais, `IF`/`ELSE` e `WHILE` com `BREAK` e `CONTINUE`.

- **`exemplos/exemplo_rejeitado.txt`**  
  Programa propositalmente inválido contendo dois erros sintáticos (uso de `-` em identificador na linha 1 e expressão incompleta após `+` sem `;` na linha 3).

---

### Testes (`testes/`)

- **`testes/testar.py`**  
  Script de testes automatizados (sem dependências externas) organizado em quatro suítes:
  - `testar_exemplos()`: valida `exemplo_aceito.txt`, `exemplo_rejeitado.txt` e tenta ler `exemplos/todos_os_itens.txt` (caso esse arquivo esteja presente).
  - `testar_expressoes()`: verifica precedência, associatividade à esquerda, parênteses e restrição de um operador relacional por expressão.
  - `testar_lexico()`: verifica casamento de operadores compostos, palavras reservadas, distinção entre variável e rotina e erros léxicos.
  - `testar_comandos()`: verifica declarações, sub-rotinas, desvios, programa vazio e detecção de `;` ausente.

---

## Como Usar

### Pré-requisitos

- **Python 3.10+** (utiliza *type hints* modernos como `list[str]` e `str | None`). Não requer bibliotecas externas.

### Analisando um arquivo pela linha de comando

Execute `main.py` passando o caminho do arquivo-fonte como único argumento:

```bash
python main.py exemplos/exemplo_aceito.txt
```

Para testar o exemplo com erros:

```bash
python main.py exemplos/exemplo_rejeitado.txt
```

Durante a execução (quando não há erro léxico):
1. O programa informa quantos tokens foram gerados e pergunta se você deseja exibi-los (`s`/`n`).
2. Em seguida, executa a análise sintática. Se o programa for aceito, pergunta se você deseja exibir a árvore sintática (`s`/`n`).
3. Ao final, grava automaticamente o relatório completo em `saidas/<nome_do_arquivo>_saida.txt` (por exemplo, `saidas/exemplo_aceito_saida.txt`).

### Usando como módulo Python

Você também pode importar a função `compilar` diretamente em outros scripts:

```python
from analisador import compilar
from analisador.parser import formatar_arvore

codigo = """
integer x = 10;
PRINT(x + 2);
"""

resultado = compilar(codigo)

if resultado.ok:
    print("\n".join(formatar_arvore(resultado.arvore)))
else:
    print("Erros léxicos:", resultado.erros_lexicos)
    print("Erros sintáticos:", resultado.erros_sintaticos)
```

### Executando os testes

```bash
python testes/testar.py
```

---

## Sintaxe da Linguagem

A linguagem é sensível a maiúsculas e minúsculas (*case-sensitive*), não possui suporte a comentários e encerra declarações e comandos simples com `;`.

### 1. Convenções Léxicas e Tipos

- **Tipos primitivos**: `integer` (números inteiros não negativos no literal, ex.: `0`, `42`) e `boolean` (`True` ou `False`).
- **Variáveis**: devem começar com letra minúscula e conter apenas letras minúsculas e dígitos (`[a-z][a-z0-9]*`). Ex.: `x`, `soma`, `nota1`.
- **Rotinas** (`function` e `procedure`): devem conter apenas letras maiúsculas e dígitos, começando por maiúscula (`[A-Z][A-Z0-9]*`). Ex.: `SOMA`, `IMPRIME`, `PASSO2`.
- **Palavras reservadas**:
  - Minúsculas: `integer`, `boolean`, `function`, `procedure`
  - Maiúsculas: `IF`, `ELSE`, `WHILE`, `PRINT`, `RETURN`, `BREAK`, `CONTINUE`
  - Booleanos: `True`, `False`

---

### 2. Declaração de Variáveis

Variáveis podem ser declaradas com ou sem valor inicial:

```text
integer x;
integer y = 10;
boolean ativo = True;
boolean ok;
```

---

### 3. Atribuição

Atribui o resultado de uma expressão a uma variável já existente:

```text
x = 5;
x = x + 2 * y;
ativo = x >= 10;
```

---

### 4. Expressões e Operadores

Ordem de precedência (da maior para a menor):

1. **Fatores**: números, `True`, `False`, variáveis, chamadas de função e subexpressões entre parênteses `(...)`.
2. **Multiplicação e divisão**: `*`, `/` (associativos à esquerda).
3. **Adição e subtração**: `+`, `-` (associativos à esquerda).
4. **Relacionais**: `==`, `!=`, `<`, `<=`, `>`, `>=`.

> **Regra importante:** Cada expressão aceita **no máximo um** operador relacional (por exemplo, `a < b < c` é rejeitado pela gramática).

```text
integer r = (a + b) * 2 / 4;
boolean teste = r != 0;
```

---

### 5. Condicionais (`IF` e `ELSE`)

A condição deve estar entre parênteses `(...)` e os blocos devem usar chaves `{ ... }`. O bloco `ELSE` é opcional:

```text
IF (x > 10) {
    PRINT(x);
}

IF (ativo == True) {
    x = x - 1;
} ELSE {
    x = 0;
}
```

---

### 6. Loops (`WHILE`, `BREAK` e `CONTINUE`)

O laço `WHILE` repete o bloco enquanto a condição entre parênteses for verdadeira. Dentro do bloco é possível usar `BREAK;` para interromper o laço e `CONTINUE;` para pular para a próxima iteração:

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

---

### 7. Funções e Procedimentos (`function` e `procedure`)

Sub-rotinas são definidas no nível principal do programa (não é permitido declarar `function` ou `procedure` dentro de outro bloco):

- **`function`**: retorna um valor usando `RETURN <expressao>;` e pode ser usada dentro de expressões ou chamadas diretamente.
- **`procedure`**: executa comandos sem necessidade de retorno (também pode ser chamada como comando).

```text
function SOMA(integer a, integer b) {
    integer r = a + b * 2;
    RETURN r;
}

function ZERO() {
    RETURN 0;
}

procedure IMPRIME(integer n) {
    PRINT(n);
}

integer total = SOMA(3, 4);
IMPRIME(total);
```

---

### 8. Impressão (`PRINT`)

Exibe o valor de uma expressão (variável, constante, operação ou chamada de função):

```text
PRINT(x);
PRINT(10);
PRINT(SOMA(1, 2));
```

Veja um exemplo completo funcional em [`exemplos/exemplo_aceito.txt`](exemplos/exemplo_aceito.txt).

