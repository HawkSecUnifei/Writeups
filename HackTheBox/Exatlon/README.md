# WriteUp: Exatlon

## Descrição do Desafio:
**Autor**: [yemresaritoprak](https://app.hackthebox.com/users/158119) \
**Plataforma**: [Hack The Box](https://app.hackthebox.com/challenges/Exatlon) \
**Categoria**: Reversing \
**Dificuldade**: Fácil \
**Data**: 2020 \
**Descrição**:
> Can you find the password?

## Passo a Passo da Solução
### 1. Análise do arquivo fornecido
O desafio vem com um executável Linux chamado `exatlon_v1`. Rodando, ele mostra um banner e pede uma senha. Se a senha estiver errada, ele responde `[-] ;(` e pede de novo (digitando `q` o programa fecha).

O `file` já mostra algo estranho: o binário não tem *section headers*. Dando um `strings`, aparece o motivo:

```bash
$ strings exatlon_v1 | grep UPX
UPX!
$Info: This file is packed with the UPX executable packer http://upx.sf.net $
$Id: UPX 3.95 Copyright (C) 1996-2018 the UPX Team. All Rights Reserved. $
```

O binário está comprimido com o **UPX**. Isso é comum em malware e em desafio de CTF, porque o código de verdade só aparece na memória quando o programa roda, e o Ghidra não consegue analisar o arquivo como está.

### 2. Descomprimindo
Como o UPX não foi modificado, o próprio UPX desfaz a compressão:

```bash
$ upx -d exatlon_v1 -o exatlon_unpacked
...
        File size         Ratio      Format      Name
   --------------------   ------   -----------   -----------
   2210504 <-    709524   32.10%   linux/amd64   exatlon_unpacked
```
[solve.py](https://github.com/user-attachments/files/35899716/solve.py)

Com o binário descomprimido, o `strings` já fica bem mais interessante:

```bash
$ strings exatlon_unpacked | grep -A2 "Password"
[+] Enter Exatlon Password  : 
1152 1344 1056 1968 1728 816 1648 784 1584 816 1728 1520 1840 1664 784 1632 1856 1520 1728 816 1632 1856 1520 784 1760 1840 1824 816 1584 1856 784 1776 1760 528 528 2000 
[+] Looks Good ^_^ 
```

Aquela sequência de números parece ser a senha codificada. Falta descobrir como ela foi codificada.

### 3. Analisando o assembly
O binário não está *stripped*, então no Ghidra dá para ir direto nas funções `main()` e `exatlon()`. É um programa em C++, então o código decompilado vem cheio de `std::string`, mas limpando fica assim:

{% code title="exatlon" overflow="wrap" lineNumbers="true" %}

```cpp
std::string exatlon(const std::string &input)
{
  std::string out = "";
  for (char c : input) {
    out += std::to_string(c << 4) + " ";
  }
  return out;
}
```

{% endcode %}

{% code title="main" overflow="wrap" lineNumbers="true" %}

```cpp
int main()
{
  while (true) {
    // imprime o banner, com uns sleep() no meio
    std::string password;
    std::cout << "[+] Enter Exatlon Password  : ";
    std::cin >> password;

    if (exatlon(password) == "1152 1344 1056 1968 ... 528 528 2000 ") {
      std::cout << "[+] Looks Good ^_^ " << std::endl;
      break;
    }
    if (password == "q") {
      break;
    }
    std::cout << "[-] ;(\n";
  }
  return 0;
}
```

{% endcode %}

A função `exatlon()` pega cada caractere da senha, faz um `shl eax, 0x4` (desloca 4 bits para a esquerda, o mesmo que multiplicar por 16) e escreve o número em decimal, separado por espaço. Depois a `main()` compara o resultado com aquela sequência que vimos no `strings`.

Então, para desfazer, é só dividir cada número por 16 (ou deslocar 4 bits para a direita). Por exemplo: `1152 / 16 = 72`, que é o `H`, e `1344 / 16 = 84`, que é o `T`.

### 4. Exploit

{% code title="solve.py" overflow="wrap" lineNumbers="true" %}

```py
expected = "1152 1344 1056 1968 1728 816 1648 784 1584 816 1728 1520 1840 1664 784 1632 1856 1520 1728 816 1632 1856 1520 784 1760 1840 1824 816 1584 1856 784 1776 1760 528 528 2000"

flag = ""
for n in expected.split():
    flag += chr(int(n) >> 4)

print(flag)
```

{% endcode %}

```bash
$ python3 solve.py
HTB{l3g1c3l_sh1ft_l3ft_1nsr3ct1on!!}

$ ./exatlon_v1
...
[+] Enter Exatlon Password  : HTB{l3g1c3l_sh1ft_l3ft_1nsr3ct1on!!}
[+] Looks Good ^_^
```

### Flag
`HTB{l3g1c3l_sh1ft_l3ft_1nsr3ct1on!!}`

## Autor da WriteUp
[Membro de Exploitation - Matheus Inhan](https://github.com/Soon-pyt)
