# Playbook: da pasta vazia ao medidor de uso de IA

Para quem quer construir a própria versão ou acrescentar outra IA. Quem só quer medir usa o [guia](https://inematds.github.io/40bilhoes/guia/).

## O desenho

```mermaid
flowchart LR
  A[registros do Claude Code] --> M[medir.py]
  B[registros do Codex] --> M
  P[precos.json] --> M
  T[textos.json] --> M
  G[histórico do git] --> R[produzi.py]
  T --> R
  M --> V[tokens, valor na API, mudança]
  R --> W[projetos e commits]
  V --> D[você decide]
  W --> D
```

## A pasta

```
40bilhoes/
  medir.py        lê os registros, soma e aplica o preço
  produzi.py      conta commits e projetos novos
  precos.json     preço por milhão de tokens, data e fontes
  textos.json     as frases da resposta, em três idiomas
  testes.py       11 testes com registros inventados
  dados/          caso.json, só com somas
  METODO.md       de onde saiu cada número
  guia/           a página, com en/ e es/
```

## Etapa 1: a tabela de preços

```
Crie precos.json com o preço por milhão de tokens de cada modelo que eu uso, lido agora nas páginas oficiais da Anthropic e da OpenAI. Separe entrada, gravação de cache de 5 minutos e de 1 hora, leitura de cache e saída. Guarde a data e os endereços. Modelo que cobra mais em pedido longo tem os dois preços e o tamanho em que muda.
```

Pronto quando: você abre a página oficial e acha os mesmos números.

## Etapa 2: somar o Claude Code

```
Crie medir.py, em Python sem dependências. Leia ~/.claude*/projects/**/*.jsonl. Cada resposta aparece em várias linhas com o mesmo id: vale a última. Some entrada, gravação de cache, leitura de cache e saída, com a data no fuso do computador. Duas contas podem dividir a mesma pasta por link: conte uma vez. Não mostre nenhum texto das conversas.
```

Pronto quando: uma resposta repetida em duas linhas conta uma vez só.

## Etapa 3: somar o Codex

```
Acrescente ~/.codex*/sessions/**/*.jsonl. O Codex grava o total acumulado da sessão, não o de cada resposta: some as diferenças e ignore linha igual à anterior. O modelo está na linha turn_context.
```

Pronto quando: totais de 1, 1 e 3 milhões somam 3 milhões, não 5.

## Etapa 4: o valor na API e a resposta

```
Multiplique cada tipo de token pelo preço dele em precos.json e some em US$. Tire a data do fim do nome do modelo antes de procurar o preço. Se a resposta do Claude trouxe um conselheiro (iterations com type advisor_message: outro modelo que opina no meio), cobre a parte dele no preço do modelo dele. No Codex, a entrada já inclui o que veio do cache: tire essa parte da entrada antes de cobrar. Só para modelo que tem dois preços em precos.json (hoje, o Haiku 5.5): acima do tamanho guardado, use o preço de pedido longo. No Codex, use sempre o preço Standard de pedido curto e anote no README que esse valor é um piso. Modelo sem preço fica fora do valor e aparece na resposta com o nome. Ponha todas as frases em textos.json, em português, inglês e espanhol, com a opção --idioma, e escreva número e dólar no jeito de cada língua. Diga sempre que é valor equivalente em API, não a fatura.
```

Pronto quando: 1 milhão de tokens de saída de um modelo de US$ 20 dá US$ 20, nos três idiomas. No Codex, 3 milhões de entrada com 1 milhão vindo do cache cobram 2 milhões no preço cheio e 1 milhão no de cache.

## Etapa 5: comparar sem enganar

```
Compare os últimos N dias fechados com os N anteriores. Se um dos programas não tiver registro desde o começo da janela anterior, não mostre a mudança: diga desde quando há registro e sugira a maior janela que dá para comparar.
```

Pronto quando: com registro só dos últimos 28 dias, a resposta sugere 14 e não traz porcentagem.

## Etapa 6: contar o que saiu

```
Crie produzi.py. Dada uma pasta, ache os projetos com git e conte, nas mesmas duas janelas, commits meus sem merge, projetos mexidos e projetos novos. O mesmo commit em duas cópias conta uma vez. Projeto que clonei de outra pessoa não é novo meu. Só leia, não mude nada.
```

Pronto quando: um projeto clonado aparece como mexido, mas não como novo.

## Etapa 7: testar

```
Escreva testes.py com registros inventados em pasta temporária: resposta repetida, conta dividida, dia de hoje fora, modelo sem preço, linha estragada, registro apagado e os três idiomas.
```

Pronto quando: `python3 testes.py` termina em `OK`.

## Acrescentar outra IA

Ela precisa gravar no computador a data, o modelo e os tokens de cada resposta. Escreva uma função que leia um arquivo e devolva, para cada resposta, uma linha `(dia, serviço, modelo, tokens, valor)`, ligue a pasta em `arquivos()` e ponha o preço em `precos.json`.

## Rodar todo mês

No Linux ou no Mac, uma linha no `crontab -e` guarda o resultado no dia 1º, às 8 h (troque o caminho):

```
0 8 1 * * cd ~/40bilhoes && python3 medir.py >> ~/meu-uso-de-ia.txt
```

## Quem faz o quê

| Passo | Quem |
|---|---|
| Ler os preços oficiais e pôr a data | a sua IA, e você confere |
| Somar e comparar | `medir.py` e `produzi.py` |
| Dizer o que ficou pronto de verdade | você |
| Decidir sobre o plano | você |
