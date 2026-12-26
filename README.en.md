# 40 Billion: how much is your AI use worth?

[![40 Billion: a tower of glowing glass cubes](guia/assets/banner-en.jpg)](https://inematds.github.io/40bilhoes/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## What it is

You want to know whether the AI you pay for every month is worth it. This free kit reads the Claude Code and Codex logs on your computer and answers three questions: how much you used, what got finished, and how much it would cost if you paid per use, through the API (the pay-as-you-go access to these AI models). It also includes INEMA's own case, open for anyone to see: 40.7 billion tokens in 30 days (a token is a piece of a word), what came out of them, and the US$ 29,216 they would cost on the API. This is an equivalent value, not what was actually spent. In Brazilian reais, that is about R$ 166,000; at the same pace, a year would come to US$ 351,000, or R$ 1.99 million (a projection, at the exchange rate of December 24, 2026).

## 📖 User guide

Full guide: **https://inematds.github.io/40bilhoes/guia/en/** · Build it from scratch: **[PLAYBOOK.en.md](PLAYBOOK.en.md)** · Where each number came from: **[METODO.md](METODO.md)** (in Portuguese)

## Ask your AI to do it with you

Open Claude Code or Codex on the computer where you work with AI and paste:

```
I want to measure how much AI I use on this computer, what got finished, and how much it would cost on the API. Use the kit at https://github.com/inematds/40bilhoes, answer in English using plain language, and use --idioma en with both programs (medir.py and produzi.py).
1. Read the README and tell me in a few lines what the kit reads and what it does not send. Wait for my yes before downloading.
2. Run the tests and then the meter for the last 30 days. Show the tokens, the equivalent value on the API, and the change. If the program says it can't compare, use the period it suggests.
3. Ask me which folder my projects are in and run the output counter for the same period.
4. Put it all together in one table: how much I used, what came out, how much it would cost on the API.
5. Ask me how much I pay for my subscription, whether I often hit the plan's limit, and what got finished that the program can't see. Only then tell me whether the plan seems to have room to spare, to be the right size, or to be too big.
The API value is a comparison, not my bill: don't call it spending or savings. Don't show excerpts from my conversations and don't make up numbers.
```

## How much it costs

The guide and the kit are free. Measuring uses no AI and creates no usage charges: it is two programs that add up numbers on your computer. You need to already have Claude Code or Codex, which come with Claude and ChatGPT subscriptions; check the price on the official website. Asking the AI to run it and explain the results uses up a little of your plan's limit.

## What's in the kit

This kit helps you find out how much AI you use, what got finished, and how much it would cost on the API. For that, you get:

| Item | What it's for |
|---|---|
| Usage meter (`medir.py`) | adds up Claude Code and Codex tokens and shows the value on the API |
| Output counter (`produzi.py`) | counts projects and saved changes in the same period |
| Answers in three languages (`textos.json`) | Portuguese, English and Spanish, through the `--idioma` option |
| Price table (`precos.json`) | official prices, with the date and both sources |
| Our case in data (`dados/caso.json`) | INEMA's totals by week and by month |
| [Method](METODO.md) (in Portuguese) | where each number came from and what was left out |
| [Playbook](PLAYBOOK.en.md) | how to build the meter from scratch |
| 11 automated tests (`testes.py`) | check the totals, the prices and the languages |

---

## Technical installation

You need Python 3.8 or newer, with no dependencies, and git for the output counter. Tested on Linux, with Python 3.12, on December 26, 2026.

```bash
git clone https://github.com/inematds/40bilhoes
cd 40bilhoes
python3 testes.py                        # 11 tests
python3 medir.py --idioma en  # last 30 days, compared with the 30 before
python3 medir.py --dias 14 --idioma en   # another time window, answer in English
python3 produzi.py ~/projetos --idioma en            # commits and new projects in one of your folders
python3 produzi.py ~/projetos --idioma en --autor me@example.com --autor other@example.com
```

The `--json` option returns the same numbers for another program to use.

### What it reads

| Program | Where the logs are | What is used |
|---|---|---|
| Claude Code | `~/.claude*/projects/**/*.jsonl` | date, model and token count |
| Codex | `~/.codex*/sessions/**/*.jsonl` | date, model and running total |

The text of your conversations is in these same files. The program reads each line, takes the numbers, and does not show or save the rest. Nothing goes to the internet.

### Limits

- **Deleted logs.** Claude Code deletes conversations older than 30 days (`cleanupPeriodDays`, in `~/.claude/settings.json`). If the previous time window is not complete, `medir.py` does not show the change and suggests a shorter window. To keep 90 days: `"cleanupPeriodDays": 90`. It applies from then on.
- **Sessions with no log.** An automated routine that does not save its conversation does not show up. In our case, `medir.py` shows 31.7 billion, while telemetry (the meter built into Claude Code) shows 40.7.
- **Price.** Codex is priced at the Standard rate for short requests: it is a minimum. For Claude, the calculation leaves out fast mode, the batch discount and the regional surcharge. A model that is not in `precos.json` is left out of the value and is listed in the answer.
- **Commits.** A commit is a change saved with git. `produzi.py` counts those made with the email set up in git; for others, use `--autor`. The INEMA case also excludes commits that only hand work over from one session to another.

## The process, from start to finish

🧠 person · ⚙️ script · 🤖 AI

1. ⚙️ `python3 testes.py`: checks the kit.
2. ⚙️ `python3 medir.py --idioma en`: tokens, value on the API and change.
3. ⚙️ `python3 produzi.py <folder> --idioma en`: what was saved in the same period (replace `<folder>` with your folder).
4. 🧠 Add whatever does not become a commit, and the price of your subscription.
5. 🤖 Put it all in one table and say whether the plan has room to spare, is the right size, or is too big.
6. 🧠 New model or new price: check the official page, then change `precos.json` and the `conferido_em` (checked on) date.

[MIT](LICENSE) license. Made at [INEMA.CLUB](https://inema.club).
