# WriteUp: Industry Secret

## Descrição do Desafio:
**Autor**: [Leeky](https://app.hackthebox.com/users/129896) \
**Plataforma**: [Hack The Box](https://app.hackthebox.com/challenges/Industry%20Secret) \
**Categoria**: Reversing \
**Dificuldade**: Fácil \
**Data**: 2025 \
**Descrição**:
> Recent information revealed that part of our Critical Industrial Machinery might previously been implanted with a backdoor to permanently shut it down. We need you to analyze the firmware currently running on our devices and verify this claim.

## Passo a Passo da Solução
### 1. Análise do arquivo fornecido
O desafio vem com um único arquivo, o `zephyr.elf`. Pelo `file`, dá para ver que não é um executável comum de PC:

```bash
$ file zephyr.elf
zephyr.elf: ELF 32-bit LSB executable, ARM, EABI5 version 1 (SYSV), statically linked, with debug_info, not stripped
```

É um firmware ARM feito com o **Zephyr**, um sistema operacional para microcontroladores. Pelas *strings* (`*** Booting nRF Connect SDK v2.9.0 ***`, `uart@40002000`), ele roda num chip da Nordic (nRF52), e a comunicação com o operador é feita pela UART. A boa notícia é que ele não está *stripped*, então os nomes das funções estão lá.

O `strings` já entrega bastante coisa:

```bash
$ strings zephyr.elf | grep -i -E "machinery|logs|stop|shutdown|secret|backdoor"
** Critical Industrial Machinery **
[1] READ LOGS
[2] EMERGENCY STOP
Remote Emergency Stop
System Shutdown...
secretpassword
Backdoor enabled
...
```

Tem um menu com duas opções, uma senha fixa e uma mensagem de "backdoor ativada". Agora é ver como tudo isso se liga.

### 2. Analisando a `main()`
No Ghidra (escolhendo *ARM Cortex, little endian*), além de um monte de funções do Zephyr, aparecem quatro funções do próprio programa: `main`, `encode`, `shuffle` e `print_uart`. A `main()`, depois de limpar, fica mais ou menos assim:

{% code title="main" overflow="wrap" lineNumbers="true" %}

```c
int main(void)
{
  char buf[64];
  bool unlocked = false, backdoor = false, stopped = false;

  // configura a UART e imprime o menu
  print_uart("** Critical Industrial Machinery **\r\n");
  print_uart("[1] READ LOGS\r\n");
  print_uart("[2] EMERGENCY STOP\r\n");

  while (k_msgq_get(&uart_msg_queue, buf, K_FOREVER) == 0) {
    if (memcmp(buf, "1", 2) == 0) {
      if (stopped) print_uart("0% Operational\r\nAll Systems Offline\r\n");
      else         print_uart("100% Operational\r\nAll Systems Online\r\n");
    }
    else if (memcmp(buf, "2", 2) == 0) {
      if (backdoor) { print_uart("System Shutdown...\r\n"); stopped = true; }
      else          print_uart("Remote Emergency Stop\r\nIs DISABLED\r\n");
    }
    else if (memcmp(buf, "secretpassword", 15) == 0) {
      unlocked = true;
    }
    else if (unlocked && strlen(buf) == 20) {
      for (int i = 0; i < 20; i++) {
        buf[i] = encode(buf[i], i);
      }
      if (memcmp(buf, target, 21) == 0) {
        print_uart("Backdoor enabled\r\n");
        backdoor = true;
      }
    }
  }
  return 0;
}
```

{% endcode %}

Então a backdoor existe mesmo, e funciona em duas etapas:
1. Mandar `secretpassword` pela UART "destrava" o modo escondido.
2. Depois, mandar uma senha de 20 caracteres que, passada pela `encode()`, fique igual a um array `target` guardado no firmware. Se bater, a opção `[2] EMERGENCY STOP` passa a desligar a máquina de verdade.

A segunda senha é a flag. O `target` fica na memória logo depois da string `Backdoor enabled`:

```
f4 6b f0 17 20 4b d2 62 9a b1 8b d1 77 f1 66 1f 29 b4 0b eb
```

### 3. Entendendo a `encode()`
A `encode(c, i)` recebe o caractere e a posição dele na senha, e faz três coisas:

{% code title="encode" overflow="wrap" lineNumbers="true" %}

```c
unsigned char encode(char c, int i)
{
  c = shuffle(c);                     // 1. substituição por uma tabela

  int a, b;                           // 2. troca dois bits de lugar
  switch (i % 5) {
    case 0: a = 2; b = 5; break;
    case 1: a = 0; b = 6; break;
    case 2: a = 1; b = 3; break;
    case 3: a = 3; b = 5; break;
    case 4: a = 2; b = 4; break;
  }
  c = troca_bits(c, a, b);

  return c - subs[i % 11];            // 3. subtrai uma constante
}
```

{% endcode %}

- A `shuffle()` é uma tabela de substituição: para caracteres entre `!` (`0x21`) e `~` (`0x7e`), ela devolve `tabela[c - 0x21]`, onde a tabela é a string `B2yO^?3[1$g5*,JKI4zsowp~HWT(9)ZUtLk\7";rxb|RQnP]!G`mD+e'>{Yhc/a0CN8q=}A<vSX&f@i_u6.-E#Vlj:%FdM` que aparece na memória do firmware.
- A troca de bits usa dois pares de bits que dependem de `i % 5`. No assembly isso aparece como duas tabelas de 4 bytes (`00 01 03 02` e `06 03 05 04`) mais o caso especial de `i % 5 == 0`.
- A subtração depende de `i % 11`. O Ghidra mostra isso como um `switch` (no assembly, um `tbb`), e as constantes são `0x62, 0x02, 0x56, 0xf6, 0x46, 0x0c, 0x99, 0x14, 0x85, 0xab, 0xba`.

### 4. Exploit
Daria para inverter cada passo, mas como cada caractere é codificado sozinho (só depende dele e da posição), é bem mais simples testar todos os caracteres imprimíveis em cada posição e ver qual deles gera o byte certo do `target`. São só 20 posições vezes 94 caracteres.

{% code title="solve.py" overflow="wrap" lineNumbers="true" %}

```py
table = "B2yO^?3[1$g5*,JKI4zsowp~HWT(9)ZUtLk\\7\";rxb|RQnP]!G`mD+e'>{Yhc/a0CN8q=}A<vSX&f@i_u6.-E#Vlj:%FdM"
target = bytes.fromhex("f46bf017204bd2629ab18bd177f1661f29b40beb")

swaps = [(2, 5), (0, 6), (1, 3), (3, 5), (2, 4)]
subs = [0x62, 0x02, 0x56, 0xf6, 0x46, 0x0c, 0x99, 0x14, 0x85, 0xab, 0xba]

def encode(c, i):
    c = ord(table[c - 0x21])

    a, b = swaps[i % 5]
    bit_a = (c >> a) & 1
    bit_b = (c >> b) & 1
    c &= ~((1 << a) | (1 << b))
    c |= (bit_a << b) | (bit_b << a)

    return (c - subs[i % 11]) % 256

password = ""
for i in range(20):
    for c in range(0x21, 0x7f):
        if encode(c, i) == target[i]:
            password += chr(c)
            break

print(password)
```

{% endcode %}

```bash
$ python3 solve.py
HTB{H4CKED_H4RDWARE}
```

Em cada posição só existe um caractere que funciona, então não tem ambiguidade. Na placa, a sequência para ativar a backdoor seria `secretpassword`, depois `HTB{H4CKED_H4RDWARE}` e por fim a opção `2`, que agora responde `System Shutdown...`.

### Flag
`HTB{H4CKED_H4RDWARE}`

## Autor da WriteUp
[Membro de Exploitation - Matheus Inhan](https://github.com/Soon-pyt)
