#!/usr/bin/env python3
"""medir.py — quantos tokens você usou no Claude Code e no Codex, e quanto isso custaria na API.

Lê só os registros que os dois programas já gravam no seu computador. Não usa IA, não acessa a internet e não mostra
nenhum texto das conversas: só somas. Preços em precos.json (com data e fonte; confira antes de usar).

  python3 medir.py              últimos 30 dias, comparados com os 30 anteriores
  python3 medir.py --dias 7     outra janela
  python3 medir.py --json       a mesma resposta em JSON
"""
import argparse, collections, concurrent.futures as cf, datetime as dt, glob, json, os, re, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
PRECOS = json.load(open(os.path.join(AQUI, 'precos.json'), encoding='utf-8'))


def dia(ts):
    return dt.datetime.fromisoformat(ts.replace('Z', '+00:00')).astimezone().strftime('%Y-%m-%d')


def preco_claude(modelo):
    m = re.sub(r'-20\d{6}$', '', modelo).replace('claude-', '', 1)
    return PRECOS['claude'].get(m)


def valor_claude(modelo, u):
    """(tokens, US$ ou None) de um bloco de uso do Claude."""
    e, r, s = (u.get(k) or 0 for k in ('input_tokens', 'cache_read_input_tokens', 'output_tokens'))
    w = u.get('cache_creation_input_tokens') or 0
    w1 = min(w, (u.get('cache_creation') or {}).get('ephemeral_1h_input_tokens') or 0)
    p = preco_claude(modelo)
    usd = None if not p else (e * p[0] + (w - w1) * p[1] + w1 * p[2] + r * p[3] + s * p[4]) / 1e6
    return e + w + r + s, usd


def ler_claude(arq):
    """{id da resposta: (dia, serviço, modelo, tokens, US$)}: a mesma resposta aparece em várias linhas; vale a última."""
    out = {}
    try:
        with open(arq, 'rb') as f:
            for l in f:
                if b'"usage"' not in l or b'"assistant"' not in l:
                    continue
                try:
                    j = json.loads(l)
                    m = j['message']
                    if j.get('type') != 'assistant' or m['model'].startswith('<'):
                        continue
                    linhas = [(dia(j['timestamp']), 'claude', m['model'], *valor_claude(m['model'], m['usage']))]
                    # o conselheiro (advisor) roda em outro modelo e é cobrado no preço dele
                    for it in m['usage'].get('iterations') or []:
                        if it.get('type') == 'advisor_message' and it.get('model'):
                            linhas.append((linhas[0][0], 'claude', it['model'], *valor_claude(it['model'], it)))
                    out[m.get('id') or j.get('uuid')] = linhas
                except (ValueError, KeyError, TypeError, AttributeError):
                    continue
    except OSError:
        pass
    return out


def ler_codex(arq):
    """O Codex grava o total acumulado da sessão: soma as diferenças."""
    out, modelo, antes = {}, '?', None
    try:
        with open(arq, 'rb') as f:
            for n, l in enumerate(f):
                ini = l[:400]
                if b'"turn_context"' in ini:
                    m = re.search(rb'"model":"([^"]+)"', l)
                    modelo = m.group(1).decode() if m else modelo
                elif b'"token_count"' in ini:
                    try:
                        j = json.loads(l)
                        i = j['payload'].get('info')
                        if not i:
                            continue
                        t = i['total_token_usage']
                        c = (t['input_tokens'], t['cached_input_tokens'], t['output_tokens'])
                        if c == antes:
                            continue
                        if antes and all(x >= y for x, y in zip(c, antes)):
                            e, r, s = (x - y for x, y in zip(c, antes))
                        else:
                            u = i['last_token_usage']
                            e, r, s = u['input_tokens'], u['cached_input_tokens'], u['output_tokens']
                        antes = c
                        p = PRECOS['codex'].get(modelo)
                        usd = None if not p else ((e - r) * p[0] + r * p[1] + s * p[2]) / 1e6
                        out[f'{arq}:{n}'] = [(dia(j['timestamp']), 'codex', modelo, e + s, usd)]
                    except (ValueError, KeyError, TypeError):
                        continue
    except OSError:
        pass
    return out


def arquivos(casa, desde):
    corte = dt.datetime.strptime(desde, '%Y-%m-%d').timestamp()
    vistos = set()
    for padrao, f in (('.claude*/projects', ler_claude), ('.codex*/sessions', ler_codex)):
        for raiz in glob.glob(os.path.join(casa, padrao)):
            for d, _, nomes in os.walk(os.path.realpath(raiz)):  # contas que dividem a pasta por link contam uma vez
                for n in nomes:
                    p = os.path.join(d, n)
                    if n.endswith('.jsonl') and p not in vistos and os.path.getmtime(p) >= corte:
                        vistos.add(p)
                        yield f, p


def _ler(x):
    return x[0](x[1])


def medir(casa, dias, hoje=None, processos=None):
    hoje = hoje or dt.date.today()
    corte = [str(hoje - dt.timedelta(days=n)) for n in (dias, 2 * dias)]
    lista, tudo = list(arquivos(casa, corte[1])), {}
    if processos == 1 or len(lista) < 50:
        partes = map(_ler, lista)
        for o in partes:
            tudo.update(o)
    else:
        with cf.ProcessPoolExecutor(processos or min(8, os.cpu_count() or 1)) as ex:
            for o in ex.map(_ler, lista, chunksize=20):
                tudo.update(o)
    r = {j: {'tokens': 0, 'usd': 0.0, 'respostas': 0, 'modelos': collections.Counter()} for j in ('agora', 'antes')}
    sem = collections.Counter()
    for linhas in tudo.values():
        for d, serv, modelo, n, usd in linhas:
            if not corte[1] <= d < str(hoje):  # só dias fechados
                continue
            j = r['agora' if d >= corte[0] else 'antes']
            j['tokens'] += n
            j['usd'] += usd or 0
            j['respostas'] += 1
            j['modelos'][f'{serv} · {modelo}'] += n
            if usd is None and n:
                sem[modelo] += n
    return {'dias': dias, 'de': corte[0], 'ate': str(hoje - dt.timedelta(days=1)), **r, 'sem_preco': dict(sem),
            'precos_em': PRECOS['conferido_em']}


def gente(n):
    for v, s in ((1e9, 'bilhões'), (1e6, 'milhões'), (1e3, 'mil')):
        if n >= v:
            return f'{n / v:.1f} {s}'.replace('.', ',')
    return str(int(n))


def main():
    a = argparse.ArgumentParser(description='Tokens do Claude Code e do Codex e o valor equivalente na API.')
    a.add_argument('--dias', type=int, default=30)
    a.add_argument('--json', action='store_true')
    a.add_argument('--casa', default=os.path.expanduser('~'), help='pasta onde estão .claude e .codex')
    o = a.parse_args()
    if o.dias < 1:
        a.error('--dias precisa ser 1 ou mais')
    r = medir(o.casa, o.dias)
    if o.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0
    ag, an = r['agora'], r['antes']
    if not ag['tokens'] and not an['tokens']:
        print('Não achei uso do Claude Code nem do Codex neste computador.')
        return 1
    print(f"De {r['de']} a {r['ate']} ({r['dias']} dias fechados)")
    print(f"  Tokens:                {gente(ag['tokens'])}")
    print(f"  Se fosse pela API:     US$ {ag['usd']:,.2f}")
    print(f"  Janela anterior:       {gente(an['tokens'])} · US$ {an['usd']:,.2f}")
    if an['tokens']:
        print(f"  Mudança em tokens:     {100 * (ag['tokens'] / an['tokens'] - 1):+.0f}%")
    print('  Por modelo:')
    for m, n in ag['modelos'].most_common(6):
        print(f'    {m}: {gente(n)}')
    if r['sem_preco']:
        print('  Sem preço na tabela (fora do valor em US$): ' + ', '.join(r['sem_preco']))
    print(f"  É o valor equivalente em API, não a sua fatura. Preços conferidos em {r['precos_em']}.")
    return 0


if __name__ == '__main__':
    sys.exit(main())
