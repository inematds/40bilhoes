"""Testes do kit: python3 testes.py. Tudo em pasta temporária, com registros inventados."""
import datetime as dt, json, os, subprocess, tempfile, unittest
import medir, produzi

H = dt.date(2026, 12, 26)
M = 1000000
U = {'input_tokens': M, 'cache_creation_input_tokens': 2 * M, 'cache_creation': {'ephemeral_1h_input_tokens': M}, 'cache_read_input_tokens': 10 * M, 'output_tokens': M}
OPUS = 4 + 5 + 8 + 2 + 20


def grava(p, linhas):
    with open(p, 'w', encoding='utf-8') as f:
        f.write('\n'.join(linhas))


def cl(i, d, m, u):
    return json.dumps({'type': 'assistant', 'timestamp': d + 'T15:00:00Z', 'message': {'id': i, 'model': m, 'usage': u}})


def cx(d, e, r, s):
    n = {'input_tokens': e, 'cached_input_tokens': r, 'output_tokens': s}
    return json.dumps({'timestamp': d + 'T15:00:00Z', 'type': 'event_msg', 'payload': {'type': 'token_count', 'info': {'total_token_usage': n, 'last_token_usage': n}}})


class Medidor(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.c = t.name
        os.makedirs(self.c + '/.claude/projects/a'); os.makedirs(self.c + '/.codex/sessions/x')

    def claude(self, *l): grava(self.c + '/.claude/projects/a/s.jsonl', l)

    def codex(self, *l): grava(self.c + '/.codex/sessions/x/r.jsonl', [json.dumps({'type': 'turn_context', 'payload': {'model': 'gpt-6.2-sol'}}, separators=(',', ':')), *l])

    def medir(self, dias=30): return medir.medir(self.c, dias, H, 1)

    def test_resposta_repetida_vale_a_ultima(self):
        self.claude(cl('1', '2026-12-20', 'claude-opus-5-6', {'input_tokens': 1}), cl('1', '2026-12-20', 'claude-opus-5-6', U))
        r = self.medir()['agora']; self.assertEqual(r['tokens'], 14 * M); self.assertAlmostEqual(r['usd'], OPUS)

    def test_conselheiro_no_preco_dele(self):
        self.claude(cl('2', '2026-12-20', 'claude-opus-5-6', dict(U, iterations=[{'type': 'message'}, {'type': 'advisor_message', 'model': 'claude-fable-5-2', 'input_tokens': M, 'output_tokens': M}])))
        self.assertAlmostEqual(self.medir()['agora']['usd'], OPUS + 48)

    def test_contas_que_dividem_a_pasta_contam_uma_vez(self):
        self.claude(cl('1', '2026-12-20', 'claude-opus-5-6', U)); os.makedirs(self.c + '/.claude-2'); os.symlink(self.c + '/.claude/projects', self.c + '/.claude-2/projects')
        self.assertEqual(self.medir()['agora']['tokens'], 14 * M)

    def test_janelas_e_dia_aberto(self):
        self.claude(*[cl(str(n), d, 'claude-opus-5-6', {'input_tokens': 10 ** n}) for n, d in enumerate(('2026-12-26', '2026-12-25', '2026-11-26', '2026-11-25', '2026-10-27', '2026-10-26'))])
        r = self.medir(); self.assertEqual((r['agora']['tokens'], r['antes']['tokens']), (110, 11000)); self.assertTrue(r['comparavel'])

    def test_modelo_sem_preco_e_linha_estragada(self):
        self.claude(cl('5', '2026-12-20', 'claude-novo-9', {'input_tokens': 7}), 'lixo "usage" "assistant"')
        self.assertEqual(self.medir()['sem_preco'], {'claude-novo-9': 7})

    def test_codex_acumulado(self):
        self.codex(cx('2026-12-20', M, 0, 0), cx('2026-12-20', M, 0, 0), cx('2026-12-20', 3 * M, M, M))
        r = self.medir()['agora']; self.assertEqual(r['tokens'], 4 * M); self.assertAlmostEqual(r['usd'], 2 + 2 + .1 + 10)

    def test_haiku_custa_mais_em_pedido_longo(self):
        self.claude(cl('1', '2026-12-20', 'claude-haiku-5-5', {'input_tokens': 100000}), cl('2', '2026-12-20', 'claude-haiku-5-5', {'input_tokens': 100001}))
        self.assertAlmostEqual(self.medir()['agora']['usd'], .01 + .0500005)

    def test_registro_apagado_cala_a_comparacao(self):
        self.claude(cl('1', '2026-11-28', 'claude-opus-5-6', U), cl('2', '2026-12-20', 'claude-opus-5-6', U)); self.codex(cx('2026-10-20', M, 0, 0), cx('2026-12-20', 2 * M, 0, 0))
        r = self.medir(); self.assertEqual((r['comparavel'], r['registros_desde'], r['dias_para_comparar']), (False, {'claude': '2026-11-28'}, 14))
        t = medir.relatorio(r, medir.TEXTOS['pt']); self.assertIn('começam em 2026-11-28', t); self.assertIn('--dias 14', t); self.assertNotIn('%', t); self.assertTrue(self.medir(14)['comparavel'])

    def test_tres_idiomas(self):
        self.claude(cl('1', '2026-10-27', 'claude-opus-5-6', U), cl('2', '2026-12-20', 'claude-opus-5-6', dict(U, cache_read_input_tokens=1500 * M)))
        r = self.medir()
        for i, n, d in (('pt', '1,5 bilhões', 'US$ 337'), ('en', '1.5 billion', 'US$ 337'), ('es', '1,5 mil millones', 'US$ 337')):
            t = medir.relatorio(r, medir.TEXTOS[i]); self.assertIn(n, t); self.assertIn(d, t)
        self.assertEqual({tuple(x) for x in medir.TEXTOS.values()}, {tuple(medir.TEXTOS['pt'])})
        self.assertEqual([medir.dolar(29216.4, medir.TEXTOS[i]) for i in ('pt', 'en')], ['US$ 29.216', 'US$ 29,216'])


class Producao(unittest.TestCase):
    def test_commits_projetos_novos_e_copia(self):
        with tempfile.TemporaryDirectory() as c:
            def g(r, *a, d=None, e='eu@x.com'):
                v = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1', GIT_AUTHOR_NAME='n', GIT_COMMITTER_NAME='n', GIT_AUTHOR_EMAIL=e, GIT_COMMITTER_EMAIL=e)
                if d: v.update(GIT_AUTHOR_DATE=d + 'T12:00:00', GIT_COMMITTER_DATE=d + 'T12:00:00')
                subprocess.run(['git', '-C', r, *a], check=True, capture_output=True, env=v)
            for n, cs in {'velho': [('2026-01-01', 'eu@x.com'), ('2026-12-01', 'eu@x.com'), ('2026-11-01', 'eu@x.com')], 'novo': [('2026-12-10', 'eu@x.com'), ('2026-12-26', 'eu@x.com')], 'clone': [('2026-12-10', 'outra@x.com'), ('2026-12-11', 'eu@x.com')]}.items():
                r = f'{c}/area/{n}'; os.makedirs(r); g(r, 'init'); g(r, 'config', 'user.email', 'eu@x.com')
                for d, e in cs: g(r, 'commit', '--allow-empty', '-m', d, d=d, e=e)
            subprocess.run(['cp', '-r', f'{c}/area/novo', f'{c}/area/copia'], check=True)
            r = produzi.produzi(c, 30, hoje=H)
            self.assertEqual(r['agora'], {'commits': 3, 'projetos': 3, 'novos': 1}); self.assertEqual(r['antes'], {'commits': 1, 'projetos': 1, 'novos': 0})
            self.assertEqual(produzi.produzi(c, 30, ['outra@x.com'], H)['agora']['commits'], 1)

    def test_pasta_sem_git(self):
        with tempfile.TemporaryDirectory() as c: self.assertIn('Não achei projetos', produzi.relatorio(produzi.produzi(c, 30, hoje=H), produzi.TEXTOS['pt']))


if __name__ == '__main__':
    unittest.main()
