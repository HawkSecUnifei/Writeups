# WriteUp: Bit-O-Asm-2

## Descrição do desafio:

**Categoria:** Reverse Engineering

**Descrição:**

> Descobrir o que está no registrador `eax`, com o valor em decimal.

**Formato da flag:** `academy{...}`

### Arquivos

| Arquivo | Descrição |
| --- | --- |
| `disassembler-dump0_b.txt` | Dump em assembly x86-64 (sintaxe Intel) de uma função com 8 instruções. |

## Passo a Passo da Solução

### 1. Reconhecimento

O desafio entrega apenas a saída de um disassembler, então a análise é estática:

```
<+0>:     endbr64
<+4>:     push   rbp
<+5>:     mov    rbp,rsp
<+8>:     mov    DWORD PTR [rbp-0x14],edi
<+11>:    mov    QWORD PTR [rbp-0x20],rsi
<+15>:    mov    DWORD PTR [rbp-0x4],0x9fe1a
<+22>:    mov    eax,DWORD PTR [rbp-0x4]
<+25>:    pop    rbp
<+26>:    ret
```

### 2. Prólogo e argumentos

`endbr64`, `push rbp` e `mov rbp,rsp` preparam a função. Depois, `edi` e `rsi` (provavelmente `argc` e `argv`) são salvos na pilha e não são mais usados.

### 3. Escrita na memória

Em `<+15>`, a constante `0x9fe1a` é gravada na pilha, em `[rbp-0x4]`. `DWORD PTR` indica um acesso de 4 bytes.

### 4. Carga em eax

Em `<+22>`, o valor de `[rbp-0x4]` é lido para `eax`. Como nada altera essa posição entre as duas instruções, `eax = 0x9fe1a`. As instruções `pop rbp` e `ret` não mudam `eax`.

### 5. Convertendo para decimal

0x9fe1a = 9×16⁴ + 15×16³ + 14×16² + 1×16 + 10 = **654874**

```bash
python3 -c 'print(int("0x9fe1a", 16))'
```

### 6. Resumo da solução

1. Descartar o prólogo e a cópia dos argumentos.
2. Identificar a constante gravada em `[rbp-0x4]`.
3. Seguir essa posição de memória até `eax`.
4. Converter `0x9fe1a` para decimal e montar a flag.

### Flag

`academy{654874}`

## Autor da WriteUp

[Membro de Exploitation - Porto](https://github.com/0xportoo)
