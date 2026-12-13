# T15 – Segundo pedido enquanto o leader decide

**Cartão Trello:** #9 · **Módulo:** `src/sala_equipa.py` (`pedir_autorizacao`)

## Objetivo
Só há um pedido à espera do leader de cada vez. Enquanto o leader decide o pedido da alice, o bob
recebe 486, e o pedido da alice continua à espera.

## Passos
Twinkle por linha de comandos: leader, alice e bob registados.
1. Iniciar a captura `T15-sala-equipa-ocupada.pcap`.
2. leader: `call sip:team@acme.operador`
3. alice: `call sip:team@acme.operador` (o leader recebe a MESSAGE)
4. bob: `call sip:team@acme.operador` (recebe `486 Busy Here`)
5. leader: `dtmf *` (decide o pedido da alice: 603)
6. leader: `bye`
7. Parar a captura.

## Mensagens
Depois da abertura da sala (como no T10, F1 a F6):

| # | De → Para | Mensagem |
|---|---|---|
| F1 | alice → kamailio | `INVITE sip:team@acme.operador` |
| F2 | kamailio → alice | `100 Trying` |
| F3 | kamailio → leader | `MESSAGE` (pedido da alice) |
| F4 | leader → kamailio | `200 OK` (MESSAGE) |
| F5 | bob → kamailio | `INVITE sip:team@acme.operador` |
| F6 | kamailio → bob | `486 Busy Here` |
| F7 | bob → kamailio | `ACK` |
| F8 | leader → kamailio | `INFO` · `Signal=*` |
| F9 | kamailio → leader | `200 OK` (INFO) |
| F10 | kamailio → alice | `603 Decline` |
| F11 | alice → kamailio | `ACK` |

## Resultado esperado
**486 Busy Here** para o bob (RFC 3261, 21.4.24); o pedido da alice não é afetado. Log do Kamailio:
`já há um pedido à espera do leader: 486 para sip:bob@acme.operador`.

## Captura
`captures/T15-sala-equipa-ocupada.pcap`
