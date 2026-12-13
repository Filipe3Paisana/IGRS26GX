# T14 – Quem pediu para entrar desiste (CANCEL)

**Cartão Trello:** #9 · **Módulo:** `src/sala_equipa.py` (`tratar`, CANCEL)

## Objetivo
A alice desliga antes de o leader decidir. O INVITE suspenso termina com 487 e o pedido pendente é
apagado, por isso um `#` do leader a seguir já não tem efeito.

## Passos
Twinkle por linha de comandos: leader e alice registados.
1. Iniciar a captura `T14-sala-equipa-pedido-cancelado.pcap`.
2. leader: `call sip:team@acme.operador`
3. alice: `call sip:team@acme.operador`
4. Quando aparecer a MESSAGE no leader, a alice desiste: alice: `bye` (envia CANCEL)
5. leader: `dtmf #` (já não há pedido: é ignorado)
6. leader: `bye`
7. Parar a captura.

## Mensagens
Depois da abertura da sala (como no T10, F1 a F6):

| # | De → Para | Mensagem |
|---|---|---|
| F1 | alice → kamailio | `INVITE sip:team@acme.operador` |
| F2 | kamailio → alice | `100 Trying` |
| F3 | kamailio → leader | `MESSAGE` (pedido de acesso) |
| F4 | leader → kamailio | `200 OK` (MESSAGE) |
| F5 | alice → kamailio | `CANCEL sip:team@acme.operador` |
| F6 | kamailio → alice | `487 Request canceled` (ao INVITE) |
| F7 | kamailio → alice | `200 OK` (ao CANCEL) |
| F8 | alice → kamailio | `ACK` |
| F9 | leader → kamailio | `INFO` · `Signal=#` |
| F10 | kamailio → leader | `200 OK` (INFO, ignorado) |

## Resultado esperado
**487** ao INVITE e **200 OK** ao CANCEL (RFC 3261, 9.2). O `t_check_trans()` encontra a
transação suspensa. Logs do Kamailio: `sala de equipa: sip:alice@acme.operador desistiu do pedido` e,
depois do `#`, `DTMF # do leader sem pedido pendente: ignorado`.

## Captura
`captures/T14-sala-equipa-pedido-cancelado.pcap`
