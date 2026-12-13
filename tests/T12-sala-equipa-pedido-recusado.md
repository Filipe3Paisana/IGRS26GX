# T12 – Pedido de acesso recusado pelo leader (*)

**Cartão Trello:** #9 · **Módulo:** `src/sala_equipa.py` (`tratar_dtmf`, `continuar`)

## Objetivo
Com a sala aberta, o leader carrega em `*` e a alice é recusada.

## Passos
Twinkle por linha de comandos: leader e alice registados.
1. Iniciar a captura `T12-sala-equipa-pedido-recusado.pcap`.
2. leader: `call sip:team@acme.operador`
3. alice: `call sip:team@acme.operador`
4. Quando aparecer a MESSAGE no leader: `dtmf *`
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
| F5 | leader → kamailio | `INFO` · `Signal=*` |
| F6 | kamailio → leader | `200 OK` (INFO) |
| F7 | kamailio → alice | `603 Decline` |
| F8 | alice → kamailio | `ACK` |

## Resultado esperado
**603 Decline** (RFC 3261, 21.6.2): o destino recusou explicitamente. Log do Kamailio:
`pedido de sip:alice@acme.operador RECUSADO pelo leader`. KPI `pedidos_recusados_leader` +1.

## Captura
`captures/T12-sala-equipa-pedido-recusado.pcap`
