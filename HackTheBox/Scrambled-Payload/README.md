# WriteUp: Scrambled Payload

## Descrição do Desafio:
**Autor**: [Leeky](https://app.hackthebox.com/users/129896) \
**Plataforma**: [Hack The Box](https://app.hackthebox.com/challenges/Scrambled%20Payload) \
**Categoria**: Reversing \
**Dificuldade**: Muito fácil \
**Data**: 2025 \
**Descrição**:
> During a recent malware campaign multiple of our machines were hit. We were able to recover the final payload which seems to do nothing, maybe it is targeting a specific device?

## Passo a Passo da Solução
### 1. Análise do arquivo fornecido
O desafio vem com um único arquivo, o `payload.vbs`, que é um script em VBScript com 60 mil caracteres numa linha só. Como é um "malware", não faz sentido executar: a ideia é ir tirando as camadas de ofuscação até chegar no código de verdade, tudo de forma estática.

Abrindo o arquivo, o começo é assim:

```vb
Set A = CreateObject(Chr((211*95)mod 256)&Chr((187*169)mod 256)&Chr((152*21)mod 256)&Chr(109)&...
```

Todas as strings foram trocadas por contas do tipo `Chr((211*95) mod 256)`. Resolvendo essas contas, a primeira camada fica bem legível:

```vb
Set A = CreateObject("Msxml2.DOMDocument.3.0").CreateElement("base64")
A.dataType = "bin.base64"
A.text = "ZD0iIjpmb3IgaT0wdG8gMjY3..."
Set B = CreateObject("ADODB.Stream")
B.Type = 1 : B.Open : B.Write A.nodeTypedValue
B.Position = 0 : B.Type = 2 : B.CharSet = "us-ascii"
Execute B.ReadText
```

Ou seja, ele só decodifica um base64 enorme e executa o resultado com `Execute`.

### 2. Segunda camada
Decodificando o base64, aparece outro script, formado por 9 blocos parecidos com este (encurtei os arrays):

```vb
d="":for i=0to 267:d=d+Chr((Array(143,161,176,92,...)(i)+196)mod 256):Next:Execute d
d="":for i=0to 168:d=d+Chr((Array(...)(i)+241)mod 256):Next:Execute d
d="":for i=0to 884:d=d+Chr((Array(...)(i)*117)mod 256):Next:Execute d
...
d="":for i=0to 3042:d=d+Chr((Array(...)(i)xor 183)mod 256):Next:Execute d
...
```

Cada bloco monta um pedaço de código a partir de uma lista de números, usando uma operação diferente (somar, multiplicar ou fazer XOR com uma constante), e executa. Fazendo essas mesmas contas em Python e resolvendo de novo os `Chr(...)`, chegamos no script final:

{% code title="payload (desofuscado)" overflow="wrap" lineNumbers="true" %}

```vb
Set b = CreateObject("ADODB.Stream") : b.Type = 2
b.CharSet = "us-ascii"
b.Open : b.WriteText(CreateObject("WScript.Network").ComputerName)
b.Position = 0 : b.Type = 1 : b.Position = 0
Set n = CreateObject("Msxml2.DOMDocument.3.0").CreateElement("base64")
n.dataType = "bin.base64" : n.nodeTypedValue = b.Read

Set r = New RegExp
r.Pattern = "^....................................$"
If Not r.Test(n.text) Then WScript.Quit : End If

r.Pattern = "^[MSy][FfK][ERT][yCM][efI][{31][KeN][jIS]...$"
If Not r.Test(n.text) Then WScript.Quit : End If

r.Pattern = "^[{Sp][F7H][R1t][CHG][ze5][1na][D7N][jGJ]...$"
If Not r.Test(n.text) Then WScript.Quit : End If

r.Pattern = "^[WoS][cFe][_yR][CzE][Xce][1HN][OYN][vTj]...$"
If Not r.Test(n.text) Then WScript.Quit : End If

MsgBox("Correct!")
```

{% endcode %}

Agora faz sentido o "parece não fazer nada" da descrição. O script pega o **nome do computador**, converte para base64 e testa esse base64 contra quatro regex. Se alguma falhar, ele simplesmente fecha. Ou seja, o payload só "ativa" em uma máquina com um nome específico, e esse nome é a flag.

### 3. Descobrindo o nome do computador
A primeira regex só exige que o base64 tenha 36 caracteres. As outras três são uma sequência de 36 grupos, e cada grupo diz quais caracteres podem aparecer naquela posição. Como o base64 tem que passar nas três ao mesmo tempo, basta fazer a interseção dos grupos posição por posição:

```
posição 0:  [MSy] ∩ [{Sp] ∩ [WoS]  =  S
posição 1:  [FfK] ∩ [F7H] ∩ [cFe]  =  F
posição 2:  [ERT] ∩ [R1t] ∩ [_yR]  =  R
posição 3:  [yCM] ∩ [CHG] ∩ [CzE]  =  C
...
```

Em todas as posições sobra exatamente um caractere, e juntando tudo temos `SFRCe1NjUjRNQkwzRF9WQl9TY3IxUFQxTkd9`. Decodificando esse base64, aparece a flag.

### 4. Exploit
O script abaixo faz tudo de uma vez: decodifica a primeira camada, monta os blocos da segunda, resolve os `Chr(...)`, cruza as três regex e decodifica o resultado.

{% code title="solve.py" overflow="wrap" lineNumbers="true" %}

```py
import re
import base64

vbs = open("payload.vbs").read()

code = base64.b64decode(re.search(r'A\.text = "(.+?)"', vbs)[1]).decode()

script = ""
for n, nums, op, k in re.findall(r"to (\d+):d=d\+Chr\(\(Array\(([\d,]+)\)\(i\)(\+|\*|xor )(\d+)\)mod 256\)", code):
    k = int(k)
    for x in map(int, nums.split(",")):
        if op == "+":
            script += chr((x + k) % 256)
        elif op == "*":
            script += chr((x * k) % 256)
        else:
            script += chr(x ^ k)

script = re.sub(r"Chr\(\((\d+)\*(\d+)\)mod 256\)", lambda m: '"' + chr(int(m[1]) * int(m[2]) % 256) + '"', script)
script = re.sub(r"Chr\((\d+)\)", lambda m: '"' + chr(int(m[1])) + '"', script)
script = script.replace('"&"', "")

regexes = [re.findall(r"\[(.+?)\]", p) for p in re.findall(r'Pattern="\^(\[.+?)\$"', script)]
b64 = ""
for a, b, c in zip(*regexes):
    b64 += (set(a) & set(b) & set(c)).pop()

print(base64.b64decode(b64).decode())
```

{% endcode %}

```bash
$ python3 solve.py
HTB{ScR4MBL3D_VB_Scr1PT1NG}
```

### Flag
`HTB{ScR4MBL3D_VB_Scr1PT1NG}`

## Autor da WriteUp
[Membro de Exploitation - Matheus Inhan](https://github.com/Soon-pyt)
