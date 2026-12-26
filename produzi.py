#!/usr/bin/env python3
"""produzi.py — o que ficou pronto no mesmo período: commits e projetos novos de uma pasta sua.

Lê só o histórico do git dos projetos que já estão no seu computador. Não usa IA, não acessa a internet e não muda nada.

  python3 produzi.py ~/projetos              últimos 30 dias, comparados com os 30 anteriores
  python3 produzi.py ~/projetos --dias 7     outra janela
  python3 produzi.py . --autor eu@exemplo.com --autor outro@exemplo.com
"""
import argparse, concurrent.futures as cf, datetime as dt, json, os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
TEXTOS = json.load(open(os.path.join(AQUI, 'textos.json'), encoding='utf-8'))


def git(repo, *args):
    r = subprocess.run(['git', '-C', repo, *args], capture_output=True, encoding='utf-8', errors='replace', timeout=120)
    return r.stdout.splitlines() if r.returncode == 0 else []


def repos(pasta, fundo=3):
    pasta = os.path.realpath(pasta)
    for d, subs, _ in os.walk(pasta):
        if '.git' in subs:
            yield d
            subs[:] = []  # projeto dentro de projeto não conta duas vezes
        elif d[len(pasta):].count(os.sep) >= fundo:
            subs[:] = []
        subs[:] = [s for s in subs if s != 'node_modules' and not s.startswith('.')]


def ler(repo, desde, autores):
    quem = autores or {e.lower() for e in git(repo, 'config', 'user.email')}
    linhas = [l.split('\t') for l in git(repo, 'log', '--all', '--no-merges', f'--since={desde}T00:00:00', '--format=%H%x09%ad%x09%ae', '--date=short')]
    raiz = sorted(l.split('\t') for l in git(repo, 'log', '--all', '--max-parents=0', '--format=%ad%x09%ae', '--date=short'))
    novo = raiz[0][0] if raiz and raiz[0][1].lower() in quem else None  # projeto clonado de outra pessoa não é novo seu
    return repo, quem, [(h, d) for h, d, e in linhas if e.lower() in quem], novo


def produzi(pasta, dias, autores=(), hoje=None):
    hoje = hoje or dt.date.today()
    c = [str(hoje - dt.timedelta(days=n)) for n in (dias, 2 * dias)]
    j = lambda d: 'agora' if c[0] <= d < str(hoje) else 'antes' if c[1] <= d < c[0] else None  # só dias fechados
    r = {k: {'commits': 0, 'projetos': 0, 'novos': 0} for k in ('agora', 'antes')}
    lista, vistos, quem = list(repos(pasta)), set(), set()
    with cf.ThreadPoolExecutor(8) as ex:
        for repo, q, cs, novo in ex.map(lambda x: ler(x, c[1], {a.lower() for a in autores}), lista):
            quem |= q
            mexeu = set()
            for h, d in cs:
                if j(d) and h not in vistos:  # o mesmo commit em duas cópias conta uma vez
                    vistos.add(h)
                    r[j(d)]['commits'] += 1
                    mexeu.add(j(d))
            for k in mexeu:
                r[k]['projetos'] += 1
            if novo and j(novo) in mexeu:
                r[j(novo)]['novos'] += 1
    return {'dias': dias, 'de': c[0], 'ate': str(hoje - dt.timedelta(days=1)), 'pastas': len(lista), 'autores': sorted(quem), **r}


def relatorio(r, tx):
    if not r['pastas']:
        return tx['p_nada']
    o = [tx['periodo'].format(**r)]
    for k, c in (('p_projetos', 'projetos'), ('p_novos', 'novos'), ('p_commits', 'commits')):
        o.append(f"  {tx[k]:<32} {r['agora'][c]}  ({tx['p_antes'].format(n=r['antes'][c])})")
    return '\n'.join(o + ['  ' + tx['p_autores'].format(quem=', '.join(r['autores']) or '?'), '  ' + tx['p_aviso']])


def main():
    a = argparse.ArgumentParser(description='Commits e projetos novos de uma pasta, em duas janelas iguais.')
    a.add_argument('pasta')
    a.add_argument('--dias', type=int, default=30)
    a.add_argument('--autor', action='append', default=[], help='e-mail usado nos commits; pode repetir')
    a.add_argument('--idioma', choices=sorted(TEXTOS), default='pt')
    a.add_argument('--json', action='store_true')
    o = a.parse_args()
    if o.dias < 1:
        a.error('--dias precisa ser 1 ou mais')
    if not os.path.isdir(o.pasta):
        a.error(f'pasta não encontrada: {o.pasta}')
    r = produzi(o.pasta, o.dias, o.autor)
    print(json.dumps(r, ensure_ascii=False, indent=1) if o.json else relatorio(r, TEXTOS[o.idioma]))
    return 0 if r['pastas'] else 1


if __name__ == '__main__':
    sys.exit(main())
