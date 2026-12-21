# T13 – O leader não decide a tempo

**Cartão Trello:** #9 · **Módulo:** `src/sala_equipa.py` (`falha`)

## Objetivo
Se o leader não carregar em nenhuma tecla, o pedido não fica pendurado: o temporizador da transação
suspensa expira e a alice recebe 408.

## Passos
Twinkle por linha de comandos: leader e alice registados.
1. Iniciar a captura `T13-sala-equipa-sem-resposta.pcap`.
2. leader: `call sip:team@acme.operador`
3. alice: `call sip:team@acme.operador`
4. Não carregar em nada no leader. Ao fim de cerca de 30 s, a alice recebe `408 Request Timeout`.
5. leader: `bye`
6. Parar a captura.

## Mensagens
Depois da abertura da sala (como no T10, F1 a F6):

| # | De → Para | Mensagem |
|---|---|---|
| F1 | alice → kamailio | `INVITE sip:team@acme.operador` |
| F2 | kamailio → alice | `100 Trying` |
| F3 | kamailio → leader | `MESSAGE` (pedido de acesso) |
| F4 | leader → kamailio | `200 OK` (MESSAGE) |
| F5 | kamailio → alice | `408 Request Timeout` (cerca de 30 s depois do F2) |
| F6 | alice → kamailio | `ACK` |

## Resultado esperado
**408 Request Timeout** (RFC 3261, 21.4.9). O `t_suspend` mantém o temporizador da transação a
correr (`fr_timer` do tm, 30 s). Quando expira, o tm responde 408 e corre a failure route, que apaga
o pedido pendente. Log do Kamailio: `o leader não respondeu a tempo: 408`.
KPI `pedidos_sem_resposta_leader` +1.

## Captura
`captures/T13-sala-equipa-sem-resposta.pcap`
