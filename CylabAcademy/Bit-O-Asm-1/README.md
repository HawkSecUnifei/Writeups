# WriteUp: Bit-O-Asm-1

## Descrição do desafio:

**Categoria:** Reverse Engineering

**Descrição:**

> Descobrir o que está no registrador `eax`, com o valor em decimal.

**Formato da flag:** `academy{...}`

### Arquivos

| Arquivo | Descrição |
| --- | --- |
| `disassembler-dump0_a.txt` | Dump em assembly x86-64 (sintaxe Intel) de uma função com 8 instruções. |

## Passo a Passo da Solução

### 1. Reconhecimento

O desafio entrega apenas um arquivo de texto com a saída de um disassembler. Não há binário para executar, então a análise é totalmente estática:

```
<+0>:     endbr64
<+4>:     push   rbp
<+5>:     mov    rbp,rsp
<+8>:     mov    DWORD PTR [rbp-0x4],edi
<+11>:    mov    QWORD PTR [rbp-0x10],rsi
<+15>:    mov    eax,0x30
<+20>:    pop    rbp
<+21>:    ret
```

Os registradores `rbp`, `rsp` e `rsi` indicam código de 64 bits.

### 2. Prólogo da função

`endbr64` é um marcador de proteção de fluxo de controle (Intel CET). Em seguida, `push rbp` e `mov rbp,rsp` criam o stack frame. Nenhuma dessas instruções define o valor de `eax`.

### 3. Salvando os argumentos

`edi` e `rsi` carregam os dois primeiros argumentos da função, provavelmente `argc` e `argv`. Eles são copiados para a pilha e não são usados depois.

### 4. A instrução que importa

Em `<+15>`, a constante `0x30` é carregada em `eax`:

```
mov    eax,0x30
```

As instruções seguintes, `pop rbp` e `ret`, não alteram `eax`. Esse é o valor retornado pela função.

### 5. Convertendo para decimal

0x30 = 3 × 16 + 0 = **48**

```bash
python3 -c 'print(int("0x30", 16))'
```

### 6. Resumo da solução

1. Ler o dump e identificar o código como x86-64.
2. Descartar o prólogo e a cópia dos argumentos.
3. Localizar a última escrita em `eax`: `mov eax,0x30`.
4. Converter `0x30` para decimal (48) e montar a flag.

### Flag

`academy{48}`

## Autor da WriteUp

[Membro de Exploitation - Porto](https://github.com/0xportoo)
