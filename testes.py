import datetime as dt, json, os, tempfile, medir
H = dt.date(2026, 12, 26)
def cl(i, d, m, u): return json.dumps({'type': 'assistant', 'timestamp': d + 'T15:00:00Z', 'message': {'id': i, 'model': m, 'usage': u}})
def cx(d, e, r, s): return json.dumps({'timestamp': d + 'T15:00:00Z', 'type': 'event_msg', 'payload': {'type': 'token_count', 'info': {'total_token_usage': {'input_tokens': e, 'cached_input_tokens': r, 'output_tokens': s}, 'last_token_usage': {'input_tokens': e, 'cached_input_tokens': r, 'output_tokens': s}}}})
with tempfile.TemporaryDirectory() as c:
    os.makedirs(c + '/.claude/projects/a'); os.makedirs(c + '/.claude-2'); os.symlink(c + '/.claude/projects', c + '/.claude-2/projects'); os.makedirs(c + '/.codex/sessions/x')
    u = {'input_tokens': 1000000, 'cache_creation_input_tokens': 2000000, 'cache_creation': {'ephemeral_1h_input_tokens': 1000000}, 'cache_read_input_tokens': 10000000, 'output_tokens': 1000000}
    adv = dict(u, iterations=[{'type': 'message'}, {'type': 'advisor_message', 'model': 'claude-fable-5-2', 'input_tokens': 1000000, 'output_tokens': 1000000}])
    open(c + '/.claude/projects/a/s.jsonl', 'w').write('\n'.join([
        cl('1', '2026-12-20', 'claude-opus-5-6', {'input_tokens': 1}), cl('1', '2026-12-20', 'claude-opus-5-6', u),  # repetida: vale a última
        cl('2', '2026-12-20', 'claude-opus-5-6', adv), cl('3', '2026-11-10', 'claude-opus-5-6', u),                  # janela anterior
        cl('4', '2026-12-26', 'claude-opus-5-6', u), cl('5', '2026-12-20', 'claude-novo-9', {'input_tokens': 7}), 'lixo "usage" "assistant"']))
    open(c + '/.codex/sessions/x/r.jsonl', 'w').write('\n'.join([json.dumps({'type': 'turn_context', 'payload': {'model': 'gpt-6.2-sol'}}, separators=(',', ':')),
        cx('2026-12-20', 1000000, 0, 0), cx('2026-12-20', 1000000, 0, 0), cx('2026-12-20', 3000000, 1000000, 1000000)]))
    r = medir.medir(c, 30, H, 1)
    opus = 4 + 5 + 8 + 2 + 20; codex = 2 + (1 * 2 + 1 * .1 + 10)
    assert r['agora']['tokens'] == 14e6 * 2 + 2e6 + 7 + 4e6, r['agora']
    assert abs(r['agora']['usd'] - (2 * opus + 48 + codex)) < 1e-6, r['agora']['usd']
    assert r['antes']['tokens'] == 14e6 and r['sem_preco'] == {'claude-novo-9': 7}
print('ok: 8 casos (repetida, conselheiro, link entre contas, janela anterior, dia aberto, sem preço, linha estragada, Codex acumulado)')
