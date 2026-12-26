# 40 Bilhões: quanto vale o seu uso de IA?

[![40 Bilhões: uma torre de cubos de vidro acesos](guia/assets/banner.jpg)](https://inematds.github.io/40bilhoes/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## O que é

Você quer saber se a IA que paga todo mês está valendo a pena. Este kit gratuito lê os registros do Claude Code e do Codex no seu computador e responde a três perguntas: quanto você usou, o que ficou pronto e quanto isso custaria pagando por uso, na API. Ele traz também o caso aberto do INEMA: 40,7 bilhões de tokens em 30 dias (token é um pedaço de palavra), o que saiu disso e os US$ 29.216 que custaria na API. É um valor equivalente, não o que foi gasto. Em real, seriam cerca de R$ 166 mil; no mesmo ritmo, um ano daria US$ 351 mil, ou R$ 1,99 milhão (projeção, com o dólar de 24/12/2026).

## 📖 Guia de uso

Guia completo: **https://inematds.github.io/40bilhoes/guia/** · Construir do zero: **[PLAYBOOK.md](PLAYBOOK.md)** · De onde saiu cada número: **[METODO.md](METODO.md)**

## Peça para a sua IA fazer com você

Abra o Claude Code ou o Codex no computador em que você trabalha com IA e cole:

```
Quero medir quanto uso de IA neste computador, o que ficou pronto e quanto isso custaria na API. Use o kit https://github.com/inematds/40bilhoes e fale em linguagem simples.
1. Leia o README e me diga em poucas linhas o que o kit lê e o que ele não envia. Espere o meu sim antes de baixar.
2. Rode os testes e depois o medidor para os últimos 30 dias. Mostre os tokens, o valor equivalente na API e a mudança. Se o programa disser que não dá para comparar, use o período que ele sugerir.
3. Pergunte em que pasta ficam os meus projetos e rode o contador de produção para o mesmo período.
4. Junte tudo numa tabela: quanto usei, o que saiu, quanto custaria na API.
5. Pergunte quanto pago de assinatura, se costumo bater no limite do plano e o que ficou pronto que o programa não vê. Só então me diga se o plano parece folgado, justo ou grande demais.
O valor na API é uma comparação, não a minha fatura: não chame de gasto nem de economia. Não mostre trechos das minhas conversas e não invente número.
```

## Quanto custa

O guia e o kit são grátis. Medir não gasta IA e não gera cobrança por uso: são dois programas que somam números no seu computador. Você precisa já ter o Claude Code ou o Codex, que vêm com as assinaturas do Claude e do ChatGPT; confira o preço no site oficial. Pedir à IA que rode e explique gasta um pouco do limite do seu plano.

## O que vem no kit

Este kit serve para você descobrir quanto usa de IA, o que ficou pronto e quanto isso custaria na API. Para isso, você recebe:

| Peça | Para que serve |
|---|---|
| Medidor de uso (`medir.py`) | soma os tokens do Claude Code e do Codex e mostra o valor na API |
| Contador de produção (`produzi.py`) | conta projetos e mudanças gravadas no mesmo período |
| Resposta em três idiomas (`textos.json`) | português, inglês e espanhol, pela opção `--idioma` |
| Tabela de preços (`precos.json`) | preços oficiais, com a data e as duas fontes |
| O nosso caso em dados (`dados/caso.json`) | as somas do INEMA por semana e por mês |
| [Método](METODO.md) | de onde saiu cada número e o que ficou de fora |
| [Playbook](PLAYBOOK.md) | como construir o medidor do zero |
| 11 testes automáticos (`testes.py`) | conferem as somas, os preços e os idiomas |

---

## Instalação técnica

Precisa de Python 3.8 ou mais novo, sem dependências, e do git para o contador de produção. Testado em Linux, com Python 3.12, em 26/12/2026.

```bash
git clone https://github.com/inematds/40bilhoes
cd 40bilhoes
python3 testes.py                        # 11 testes
python3 medir.py                         # últimos 30 dias, comparados com os 30 anteriores
python3 medir.py --dias 14 --idioma en   # outra janela, resposta em inglês
python3 produzi.py ~/projetos            # commits e projetos novos de uma pasta sua
python3 produzi.py ~/projetos --autor eu@exemplo.com --autor outro@exemplo.com
```

A opção `--json` devolve os mesmos números para outro programa.

### O que ele lê

| Programa | Onde ficam os registros | O que é usado |
|---|---|---|
| Claude Code | `~/.claude*/projects/**/*.jsonl` | data, modelo e contagem de tokens |
| Codex | `~/.codex*/sessions/**/*.jsonl` | data, modelo e total acumulado |

Os textos das conversas estão nesses mesmos arquivos. O programa lê a linha, tira os números e não mostra nem guarda o resto. Nada vai para a internet.

### Limites

- **Registro apagado.** O Claude Code apaga as conversas com mais de 30 dias (`cleanupPeriodDays`, no `~/.claude/settings.json`). Se a janela anterior não estiver inteira, o `medir.py` não mostra a mudança e sugere uma janela menor. Para guardar 90 dias: `"cleanupPeriodDays": 90`. Vale dali para a frente.
- **Sessão sem registro.** Rotina automática que não grava conversa não aparece. No nosso caso, o `medir.py` mostra 31,7 bilhões, e a telemetria (o medidor que vem dentro do Claude Code), 40,7.
- **Preço.** Codex no preço Standard de pedido curto: é um piso. No Claude, sem modo rápido, sem desconto de lote e sem o adicional de região. Modelo fora do `precos.json` fica fora do valor e aparece na resposta.
- **Commits.** O `produzi.py` conta os do e-mail configurado no git; para outros, `--autor`. O caso do INEMA também exclui os commits que só passam o trabalho de uma sessão para outra.

## O processo, do início ao fim

🧠 pessoa · ⚙️ script · 🤖 IA

1. ⚙️ `python3 testes.py`: confere o kit.
2. ⚙️ `python3 medir.py`: tokens, valor na API e mudança.
3. ⚙️ `python3 produzi.py <pasta>`: o que foi gravado no mesmo período.
4. 🧠 Completar com o que não vira commit e com o preço da assinatura.
5. 🤖 Juntar numa tabela e dizer se o plano está folgado, justo ou grande demais.
6. 🧠 Modelo novo ou preço novo: conferir na página oficial, mudar `precos.json` e a data `conferido_em`.

Licença [MIT](LICENSE). Feito no [INEMA.CLUB](https://inema.club).
