# WriteUp: Roast of the Month

## Descrição do Desafio:

**Categoria**: Web \
**Dificuldade**: Médio \
**Descrição**:

> Welcome Coffee Lovers come see if we have anything you like.
>
> https://roast-of-the-month.tuctf.com

## Solução

Entrando no desafio, damos de cara com um site de receitas e avaliações de torras de café. Ao acessar qualquer receita na página inicial, observamos como a aplicação estrutura suas rotas e identificadores:

```text
https://roast-of-the-month.tuctf.com/recipe/9f4d8a7c-3333-6666-aaaa-333333333333
```

Nessa página (*Nascer do Sol Etíope*, receita de autoria de Alice), notamos dois pontos importantes sobre a arquitetura da aplicação:

1. As receitas são indexadas na URL por meio de um **UUID** (`/recipe/<uuid>`), um identificador longo e não sequencial.
2. No corpo da página, existe um link indicando o **ID da avaliação** (`2041`), que redireciona para uma rota com identificador numérico sequencial (`/review/2041`).

Agora, indo para as outras rotas da aplicação, acessamos a seção **Uploads da Comunidade** (`/uploads`), onde são exibidas submissões enviadas pelos usuários:


```text
https://roast-of-the-month.tuctf.com/uploads
```

Nessa página, há um destaque chamado *Board Reserve Roast*, selecionado para avaliação durante o ciclo de degustação do mês, contendo um link direto para a avaliação feita pela equipe de jurados sob o ID `7714`.

Embora o endpoint `/recipe/<uuid>` utilize UUIDs para dificultar a descoberta de receitas privadas ou restritas, a segurança baseada apenas na imprevisibilidade do identificador falha quando outra funcionalidade da aplicação expõe esse dado sem validação de permissão, caracterizando uma vulnerabilidade de **IDOR (Insecure Direct Object Reference)**.


Ao acessar diretamente o endpoint da avaliação informada (`/review/7714`), a página exibe o aviso *"Avaliação privada por júri"*, porém não realiza nenhuma verificação de autenticação ou autorização antes de renderizar os dados associados a ela, vazando o UUID da receita avaliada:

```text
https://roast-of-the-month.tuctf.com/review/7714

Avaliação 7714
Avaliação privada por júri
UUID da receita: 9f4d8a7c-3333-6666-aaaa-333333333333
```

Utilizando o UUID vazado na avaliação privada, basta substituir o identificador na rota `/recipe/` e acessar a URL diretamente no navegador:

```text
https://roast-of-the-month.tuctf.com/recipe/9f4d8a7c-3333-6666-aaaa-333333333333
```

Ao carregar a página, temos acesso à receita restrita *Reserva Secreta do Presidente* (do autor *Presidente do Clube*) e obtemos a flag final: `TUCTF{1d0r_want_C0ff33_anym0r3}`.

```text
Reserva Secreta do Presidente

Autor: Presidente do Clube
Flag: TUCTF{1d0r_want_C0ff33_anym0r3}
```

## Autor da WriteUp

[Membro de Networking - Yasmin](https://github.com/Y-Yasmin)
