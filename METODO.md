# Como os números foram medidos

Medido em 26/12/2026. Só dias fechados. Dados agregados em `dados/caso.json`; preços em `precos.json`, com as duas fontes oficiais.

| | 26/11 a 25/12 | 27/10 a 25/11 |
|---|---|---|
| Tokens | 40,7 bilhões | 25,6 bilhões |
| Claude / Codex | 33,2 / 7,6 bi | 21,2 / 4,4 bi |
| Equivalente em API | US$ 29.216 | US$ 15.617 |
| Commits | 6.045 | 3.011 |
| Projetos públicos novos | 225 | 142 |

- **Tokens** somam entrada, gravação e leitura de cache e saída. 94% são leitura de cache, a parte mais barata.
- **Valor em API** é quanto custaria pagar por uso, no preço de tabela. Não é a fatura: o uso é por assinatura.
- **Em real e no ano:** US$ 29.216 × R$ 5,6779 = R$ 165.886 em 30 dias. O ano é projeção, não medição: 12 × 30 dias = US$ 350.592, ou R$ 1.990.626. Com a janela anterior daria US$ 187.404, ou R$ 1.064.061. Dólar: PTAX de venda do Banco Central de 24/12/2026, sem impostos.
- **Claude:** telemetria local do Claude Code (o medidor que vem dentro do programa e anota cada chamada), desde 13/10/2026. O custo por chamada bate com a tabela oficial. Conselheiro é um segundo modelo que opina no meio da resposta: ele entra no valor, mas os tokens dele não entram na contagem.
- **Codex:** registros das sessões, no preço Standard de contexto curto. É um piso: contexto longo custa mais e modelos sem preço ficam de fora.
- **Conferência:** onde há registro de conversa, telemetria e `medir.py` batem (24,6 e 24,3 bi; na sessão do meio da lista, as duas medições dão o mesmo número). Outros 8,6 bi são de 3.179 sessões automáticas que não deixam registro; por isso o `medir.py` mostra menos (31,7 bi).
- **O crescimento é de uso, não de medição:** a telemetria mede do mesmo jeito desde 13/10. As sessões sem registro de conversa quase não existiam até novembro (0,1 bi na janela anterior) e cresceram semana a semana em dezembro, com as rotinas automáticas. Só pelos registros locais, o `medir.py` mostra 31,7 contra 25,0 bi (+26%); com tudo, 40,7 contra 25,6 bi (+59%).
- **Commits:** todos os projetos, sem repetição e sem os de passagem de sessão. Incluem os feitos por rotinas automáticas.
- **Projetos:** repositórios públicos criados, sem forks.
- **Vídeos:** 16.727 públicos no YouTube em 2026, de março a 25/12. Até setembro, na maioria cortes automáticos de lives. Não há crescimento mensal de vídeos a afirmar.
- **A curva não sobe em linha reta:** a semana de 17 a 23/10 teve 10,9 bi e a seguinte, 3,8 bi. O crescimento vale entre as duas janelas de 30 dias.
