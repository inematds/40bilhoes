# Playbook: from an empty folder to an AI usage meter

For people who want to build their own version or add another AI. If you only want to measure your usage, use the [guide](https://inematds.github.io/40bilhoes/guia/en/).

## The design

```mermaid
flowchart LR
  A[Claude Code logs] --> M[medir.py]
  B[Codex logs] --> M
  P[precos.json] --> M
  T[textos.json] --> M
  G[git history] --> R[produzi.py]
  T --> R
  M --> V[tokens, API value, change]
  R --> W[projects and commits]
  V --> D[you decide]
  W --> D
```

## The folder

```
40bilhoes/
  medir.py        reads the logs, adds them up and applies the price
  produzi.py      counts commits and new projects
  precos.json     price per million tokens, date and sources
  textos.json     the sentences of the answer, in three languages
  testes.py       11 tests with made-up logs
  dados/          caso.json, totals only
  METODO.md       where each number came from (in Portuguese)
  guia/           the web page, with en/ and es/
```

## Step 1: the price table

```
Create precos.json with the price per million tokens of each model I use, read now from the official Anthropic and OpenAI pages. Separate input, 5-minute and 1-hour cache writes, cache reads and output. Save the date and the addresses. A model that charges more for long requests gets both prices and the size at which the price changes.
Answer in English and use --idioma en with both programs.
```

Done when: you open the official page and find the same numbers.

## Step 2: adding up Claude Code

```
Create medir.py, in Python with no dependencies. Read ~/.claude*/projects/**/*.jsonl. Each response appears on several lines with the same id: the last one counts. Add up input, cache writes, cache reads and output, with the date in the computer's time zone. Two accounts may share the same folder through a link: count it once. Do not show any text from the conversations.
Answer in English and use --idioma en with both programs.
```

Done when: a response repeated on two lines is counted only once.

## Step 3: adding up Codex

```
Add ~/.codex*/sessions/**/*.jsonl. Codex records the running total of the session, not the total of each response: add up the differences and ignore a line that is identical to the previous one. The model is in the turn_context line.
Answer in English and use --idioma en with both programs.
```

Done when: totals of 1, 1 and 3 million add up to 3 million, not 5.

## Step 4: the API value and the answer

```
Multiply each type of token by its price in precos.json and add it all up in US$. Remove the date from the end of the model name before looking up the price. If the Claude response included an advisor (iterations with type advisor_message: another model that gives its opinion along the way), charge its share at the price of its own model. In Codex, input already includes what came from the cache: subtract that part from the input before charging. Only for a model with two prices in precos.json (today, Haiku 5.5): above the stored size, use the long-request price. For Codex, always use the Standard short-request price and note in the README that this value is a minimum. A model with no price is left out of the value and is listed by name in the answer. Put all the sentences in textos.json, in Portuguese, English and Spanish, with the --idioma option, and write numbers and dollar amounts the way each language does. Always say that this is the equivalent value at API prices, not your bill.
Answer in English and use --idioma en with both programs.
```

Done when: 1 million output tokens of a US$ 20 model gives US$ 20, in all three languages. In Codex, 3 million input tokens with 1 million coming from the cache are billed as 2 million at full price and 1 million at the cache price.

## Step 5: comparing without misleading

```
Compare the last N complete days with the N days before them. If one of the programs has no logs going back to the start of the earlier period, do not show the change: say since when there are logs and suggest the longest period that can be compared.
Answer in English and use --idioma en with both programs.
```

Done when: with logs from only the last 28 days, the answer suggests 14 and shows no percentage.

## Step 6: counting what you produced

```
Create produzi.py. Given a folder, find the projects that use git and count, over the same two periods, my commits excluding merges, projects I worked on and new projects. The same commit in two copies counts once. A project I cloned from someone else is not a new project of mine. Only read, do not change anything.
Answer in English and use --idioma en with both programs.
```

Done when: a cloned project shows up as worked on, but not as new.

## Step 7: testing

```
Write testes.py with made-up logs in a temporary folder: repeated response, shared account, today left out, model with no price, broken line, deleted log and all three languages.
Answer in English and use --idioma en with both programs.
```

Done when: `python3 testes.py` ends with `OK`.

## Adding another AI

It needs to record on your computer the date, the model and the tokens of each response. Write a function that reads a file and returns, for each response, a row `(day, service, model, tokens, value)`, add its folder to `arquivos()` and put its price in `precos.json`.

## Running it every month

On Linux or Mac, one line in `crontab -e` saves the result on the 1st of the month, at 8 a.m. (change the path):

```
0 8 1 * * cd ~/40bilhoes && python3 medir.py --idioma en >> ~/meu-uso-de-ia.txt
```

## Who does what

| Task | Who |
|---|---|
| Read the official prices and record the date | your AI, and you check it |
| Add up and compare | `medir.py` and `produzi.py` |
| Say what actually got finished | you |
| Decide about your subscription plan | you |
